"""The covered western approaches. Outer doors to court, five passages into
the inner hall and nine into the church follow the historic plan. The marble
coursing, the open leaves and most metalwork are interpretive.
"""
from precinct import *
import envelope as shell
import mosaic,donors
from fixtures import fixtures,hang,standard
FLOOR=-.013
WALL_IN=1.781
WALL_MID=1.495
WALL_OUT=1.412
ROOF=13.152
PORTAL_Y=35.126
HALL_X=.5*(WEST+SCREEN)
# 9 openings on the east wall, 5 on the west. Survey read from fig 5.
INNER=(-28.211,-22.39,-15.183,-5.426,0.,5.426,15.183,22.39,28.211)
FIVE=(-27.18,-14.203,0.,14.203,27.18)
CENTRES=(-27.18,-20.874,-14.203,-7.166,0.,7.166,14.203,20.874,27.18)
HALF=31.09
def masterpiece():
    clone('BronzeDoor','Bronze',[.64,.76,.83],metal=.91)
    clone('BronzeEdge','Gilt',[.82,.61,.451],metal=.919)
    clone('Silver','Gilt',[.743,1.132,3.242],rough=1.28,metal=.87)
    clone('CloudGlass','Glass',0x657e83,glow=[.436,.527,.618])
def metal_leaf(key,w,h,ornament=True):
    """Unequal panels with shallow relief, capitals, border studs and pulls.
    Door panels are reusable. Hinge origin at one edge, length along +X.
    """
    if key in mesh_records:return
    p=Frame(Piece(key))
    p.box('OldDoor',w*.5,0,0,w,.153,h,.024,c=.62,grain=3)
    for s in [-1,1]:
        q=p.sub(w*.5,.079*s,0,0 if s==1 else 180)
        q.box('BronzeDoor',0,-.007,.006,w-.033,.044,h-.012,.012,c=.937)
        q.box('BronzeEdge',0,.019,.101,w-.203,.022,h-.203,.006)
        q.box('BronzeDoor',0,.024,.134,w-.264,.03,h-.274,.006,c=.742)
        for t in [-1,1]:
            for off,mat in ((.055,'BronzeEdge'),(.111,'BronzeDoor')):
                x=t*(w*.5-off)
                q.box(mat,x,.027,.033,.049,.056,h-.064,.008)
            count=max(5,round(h/.267))
            for j in range(count):
                x=t*(w*.5-.086);z=(j+.5)*h/count
                q.rod('BronzeEdge',(x,.041,z),(x,.081,z),.038,n=9)
                q.rod('BronzeDoor',(x,.072,z),(x,.089,z),.022,n=8)
        for j,(low,high) in enumerate([(.168,h*.554-.056),(h*.554+.056,h-.156)]):
            n=high-low
            r=w*.5-.206;t=r*.754
            for i,(m,delta) in enumerate([('BronzeEdge',0),('BronzeDoor',.046),('BronzeEdge',.086)]):
                x=r+.091-delta
                for side in [-1,1]:q.box(m,x*side,.034,low+delta,.036,.056,n-2*delta,.007)
                for z in [low+delta,high-delta]:q.box(m,0,.034,z-.017,2*x+.021,.056,.039,.008)
            bottom=low+.237;top=high-.172-t
            for side in [-1,1]:
                x=side*t
                q.box('BronzeEdge',x,.052,bottom,.043,.074,top-bottom,.011)
                for k in (0.,.04,.087):
                    for z in (bottom+k,top-.023-k):q.box('BronzeEdge',x,.061,z,.128-.52*k,.079,.043,.006)
            if j:q.arch('BronzeEdge',0,.058,top,t-.023,.076,.054,n=18)
            else:
                for sign in [-1,1]:q.beam('BronzeEdge',(sign*t,.063,top),(0,.063,top+t*.96),.061,.054)
            # Flared processional cross in the sunken field.
            z=low+n*.627
            width=t*.814
            for m,level,factor in [('BronzeEdge',.064,1.),('BronzeDoor',.078,.57)]:
                for side in [-1,1]:
                    z1=bottom+.146 if side<0 else high-.23-t*.58
                    b=.023*factor;a=.097*factor
                    q.profile(m,[(-b,z),(b,z),(a,z1),(-a,z1)],level,.039)
                    x=side*width
                    q.profile(m,[(0,z-b),(0,z+b),(x,z+.069*factor),(x,z-.069*factor)],level,.039)
            q.rod('BronzeEdge',(0,.071,z),(0,.129,z),.078,n=16)
            q.rod('Porphyry',(0,.113,z),(0,.133,z),.052,n=16)
            for x in [-1,1]:
                x*=r+.11
                for z in (low,high):q.rod('BronzeEdge',(x,.047,z),(x,.099,z),.066,n=12)
        for base in (h*.054,h*.553,h*.941):
            q.box('BronzeDoor',0,.02,base-.037,w-.141,.057,.068,.008,c=.83)
        # Handle sockets on the inner side. Orientation reverses on the rear.
        x=s*(w*.5-.227)
        q.rod('BronzeEdge',(x,.06,1.359),(x,.143,1.359),.082,n=16)
        q.rod('BronzeDoor',(x,.106,1.359),(x,.186,1.359),.046,n=14)
        previous=None
        for k in range(23):
            a=k*tau/22
            v=(x+.106*cos(a),.172,1.233+.118*sin(a))
            if previous:q.rod('BronzeEdge',previous,v,.014,n=8)
            previous=v
    p.mesh.save(False)
def _font_leaf_collision(p,w,h):
    # Keep the panel thin at the hinged and free edges. The raised
    # borders project farther out on both sides of the open leaf.
    p.floorpoly('Collision',[(0.,-.079),(.028,-.180),(w-.028,-.180),(w,-.079),
                            (w,.079),(w-.028,.180),(.028,.180),(0.,.079)],h,h)
    # Match the two raised bosses and the sockets and rings in metal_leaf.
    for low,high in ((.168,h*.554-.056),(h*.554+.056,h-.156)):
        z=low+(high-low)*.627
        p.box('Collision',w*.5,0,z-.079,.158,.426,.158)
    grip=w-.227
    p.profile('Collision',[(grip+x,z) for x,z in [
        (-.121,1.173),(-.064,1.101),(.064,1.101),(.121,1.173),
        (.121,1.337),(.064,1.443),(-.064,1.443),(-.121,1.337)]],0.,.532)

def opening(p,q,w,h,thick,opened,kind,mat='Pavonazzetto',royal=False,front=True,external=False):
    # Clear opening at the origin. Jamb and casement surround both sides.
    r=w*.5; t=thick*.5
    a=p.sub()
    for side in [-1,1]:
        b=a.sub(0,t*side,0,180 if side<0 else 0)
        b.box('Black',0,.029,h+.011,w+.368,.123,.162,.012)
        for j,(m,deep,u) in enumerate([('BronzeEdge' if royal else 'MarbleCut',.17,.412),(mat,.249,.343),('Giallo' if royal else 'Black',.285,.257),('BronzeDoor' if royal else 'Chalk',.321,.217),(mat,.37,.147)]):
            d=deep*.5-.061
            for sign in [-1,1]:
                x=sign*(r+.5*u-.048)
                b.box(m,x,d,-.033,u,deep,h+.081+u,.012,chip=.51,c=.92,offset=True)
            b.box(m,0,d,h-.036,w+2*u-.084,deep,u,.012,c=.97,offset=True)
        for k,(m,deep,level,sz) in enumerate([('BronzeEdge' if royal else 'MarbleCut',.473,.388,.112),('BronzeDoor' if royal else 'Pavonazzetto',.506,.488,.213),('Gilt' if royal else 'Proconnesian',.582,.69,.11)]):
            # The high moulding is seen steeply from the south vestibule.
            # Keep its upper edge behind the sightline to the red baseline.
            offset=.049 if kind=='BeautifulDoor' and side==1 and p.y>0 else .129
            b.box(m,0,offset,h+level,w+1.026+k*.19,deep,sz,.017,chip=.36)
        if royal:
            for j in range(23):
                x=(j-11)*(w+1.118)/23
                for z in (.428,.714):
                    b.rod('BronzeEdge',(x,.327,h+z),(x,.449,h+z),.057,n=10)
            for j in range(15):
                x=(j-7)*(w-.223)/15.
                b.box('BronzeDoor',x,.342,h+.209,.021,.037,.134)
                b.rod('BronzeEdge',(x,.32,h+.174),(x,.406,h+.174),.043,n=9)
            b.box('BronzeDoor',0,.406,h+.409,.466,.081,.371,.018)
            b.arch('Gilt',0,.457,h+.679,.157,.089,.042,n=16)
            for s in [-1,1]:
                b.box('Gilt',s*.18,.459,h+.481,.049,.082,.223,.008)
                b.box('Vellum',.074*s,.489,h+.571,.136,.046,.141,.005)
                for l in range(4):b.box('Bronze',.074*s,.516,h+.593+.029*l,.083,.019,.007)
        if external and side==1:
            b.voussoirs('RedBrick',0,.032,h+.863,r+.22,.29,.332,23,'Limestone',4,gap=.018)
            b.arch('Cream',0,.104,h+.863,r+.545,.261,.087,n=23)
            rosette(b,0,.087,h+1.641,.506,'Giallo','Verde')
    for sign in [-1,1]:
        a.box(mat,(r+.047)*sign,0,-.11,.177,thick+.082,h+.393,.017,c=.917,offset=True)
        q.box('Collision',sign*(r+.036),0,-.117,.181,thick+.558,h+.153)
    a.box('BronzeDoor' if royal else mat,0,0,h-.082,w+.094,thick+.302,.194,.013)
    a.slab('MarbleCut',0,0,.056,w+.892,thick+.749,.163,.023,c=.874,chip=.94)
    q.slab('Collision',0,0,.043,w+.845,thick+.73,.217)
    key='Metalwork'+kind
    metal_leaf(key,r-.031,h-.197)
    for sign in (-1,1):
        # One copy rotated 180 at the right jamb yields two opposed handles.
        turn=-sign*(99.7 if opened else .14)
        x=sign*(r-.058)
        pos=.096 if not opened else t-.176
        theta=(0. if sign==-1 else 180.)+turn
        a.instance(key,x,pos,.073,theta)
        leaf=q.sub(x,pos,.073,theta)
        font=opened and kind=='SideOfFont'
        if font:_font_leaf_collision(leaf,r-.031,h-.197)
        else:leaf.box('Collision',.5*(r-.046),0,-.082,r-.036,.213,h-.064)
        if opened:
            for z in (.457,h*.409,h*.811):
                a.drum('Bronze',x,pos,z,.096,.289,12)
                if font:q.drum('Collision',x,pos,z,.096,.289,12)

def _head_joint(i,n,r,spring,border=False,center=0.):
    # Adjacent arches share a capital. Dress the edges back to its axis
    # and leave a narrow mortar joint between the exterior stones.
    sides=([1] if i<n-1 else [])+([-1] if i else [])
    def cut(path):
        # In these three-light screens the first red and cream stones
        # lie within 350 mm of the spring. Each spans both halves once.
        common=border and max(z for x,z in path)<spring+.350
        limit=r-(.004 if border and not common else 0.)
        for side in sides:
            if all((x-center)*side<limit for x,z in path):continue
            if common and side<0:return []
            if border:
                # The inner curve starts outside the upright. Ease it
                # onto the marble so the first stone retains a bearing.
                for j in range(len(path)//2):
                    x,z=path[j]
                    if side*(x-center)>0:
                        t=max(0.,1.-(z-spring)/.410)
                        path[j]=x-side*.082*t*t*(3.-2.*t),z
            # Intersect each crossing edge with the upright axis.
            plane=center+side*limit
            result=[]
            a,b=path[-1]
            for x,z in path:
                if ((x-center)*side<limit)!=((a-center)*side<limit):
                    result.append((plane,b+(z-b)*(plane-a)/(x-a)))
                if (x-center)*side<limit:result.append((x,z))
                a,b=x,z
            if len(result)<3:return []
            path=result
            if common:
                # Mirror the dressed edge into a single closed springer.
                j=next(j for j,(x,z) in enumerate(path) if x==plane and path[j-1][0]==plane)
                path=path[j:]+path[:j]
                path.extend([(2*plane-x,z) for x,z in path[-2:0:-1]])
        return path
    return cut

def _head_bedding(p,w,depth,z,rise,n):
    # One mortar bed runs through the shared springers. Follow the 17
    # spandrel facets, turning 2 mm over the reveal to avoid a depth tie.
    r=w/(2*n)
    outer,inner=[],[]
    # Recess the outer edge and both feet by 3 mm, clear of the stone
    # extrados and the horizontal underside of the marble frame.
    radius,height=r+.265,rise+.272
    def point(x,h):return x,z+max(.003,h)
    for i in range(n):
        x=(2*i+1-n)*r
        inner.extend(point(x-(r-.002)*cos(j*pi/17),(rise-.002)*sin(j*pi/17)) for j in range(18))
        # Three facets per ordinary voussoir. Join the two outer curves
        # at the impost axis, leaving the taller keystone proud of the bed.
        if i:outer.append((x-r,z+height*sqrt(1-(r/radius)**2)))
        for j in range(46):
            dx=-radius*cos(j*pi/45)
            if (i and dx<=-r) or (i<n-1 and dx>=r):continue
            outer.append(point(x+dx,height*sin(j*pi/45)))
    # Clear the brick by 3 mm on the octagon. On the shallower porch
    # bring the bed up to 4 mm behind the projecting marble moulding.
    front=max(depth*.5+.003,depth*.373+.007+.261*.5-.004)
    back=depth*.5-.031
    p.profile('Mortar',inner+outer[::-1],(front+back)*.5,front-back)

def grille(p,w,h,rise,n=2,frame='Proconnesian',glass=None,border='RedBrick',dense=False,*,
           border_offset=0.,joined=False):
    # Each light has its own arched head. Opening at zero. The glazing bars
    # are marble transennae with daylight through the open squares.
    step=w/n;r=step*.5
    for i in range(n):
        u=step*(i+.5)-w*.5
        b=p.sub(u,0)
        if glass:
            b.profile(glass,[(-r,0),(r,0)]+[(r*cos(a*pi/18),h+rise*sin(a*pi/18)) for a in range(19)],-.043,.035)
        b.arch(frame,0,.007,h,r-.091,.261,.141,n=17,rise=rise-.079,
               cut=_head_joint(i,n,r,h) if joined else None)
        if border:
            fired=joined and border=='RedBrick'
            if fired:
                # Reserve the original wall slot in the same order. A single
                # wedge needs the granular, unjointed map at its 62 cm scale.
                b.mesh.slot(border)
                start=len(b.mesh.I)
            b.voussoirs('Mortar' if fired else border,0,.041+border_offset,h,r+.026,.253,.242,15,
                        'Cream',6,rise=rise+.033,gap=.017,cut=_head_joint(i,n,r,h,True) if joined else None)
            if fired:
                # Apply the linear clay tint once per vertex, preserving
                # the pale accents and the per-stone shade variation.
                slot=b.mesh.slot('Mortar')
                vertices={v for a0,a1,a2,m in b.mesh.I[start:] if m==slot for v in (a0,a1,a2)}
                for v in vertices:
                    red,green,blue,alpha=b.mesh.C[v]
                    b.mesh.C[v]=(round(.805*red),round(.264*green),round(.205*blue),alpha)
        dx=.229 if dense else .348
        cols=max(3,round(step/dx))
        for j in range(1,cols):
            x=-r+j*step/cols
            top=h+rise*sqrt(max(0,1-x*x/(r*r)))
            b.box(frame,x,.006,0,.049,.119,top,.004,c=.941)
        rows=round((h+rise)/dx)
        for j in range(1,rows):
            z=(h+rise)*j/rows
            length=2*r*sqrt(max(0,1-(max(z-h,0)/rise)**2))
            b.box(frame,0,.004,z-.029,length,.137,.058,.006,c=.94)
        for side in [-1,1]:
            b.box(frame,r*side,0,-.067,.127,.341,h+.091,.014)
            b.box('MarbleCut',r*side,0,h-.199,.239,.444,.194,.017)
        if i:
            b.drum('MarbleCut',-r,.171,.018,.123,h-.103,n=12,top=.104)
            b.box('Cream',-r,.163,h-.216,.354,.36,.259,.018,c=.91)
    p.box('Proconnesian',0,.061,-.19,w+.425,.631,.211,.016,chip=.73)
def real_window(p,w,depth,base,h,rise,n=2,wall='PaleBrick',frame='Chalk',top=10.1,
                glass=None,border='RedBrick',dense=False,near=False,*,border_offset=0.,joined=False):
    """The opening interrupts a straight wall segment with the same width.
    Caller closes the left/right sides and area below the sill.
    """
    for i in range(n):
        u=w*((i+.5)/n-.5)
        p.spandrel(wall,u,0,base+h,w/(2*n),depth,top,n=17,rise=rise)
        for sign in [-1,1]:
            p.box(wall,u+sign*(w/(2*n)-.039),0,base,.117,depth,h+.047)
        if i:p.drum(frame,u-.5*w/n,0,base,.153,h,n=16)
    grille(p.sub(0,.221-depth*.5 if near else depth*.373,base),w,h,rise,n,frame,glass,border,dense,
           border_offset=border_offset,joined=joined)
    if joined and border=='RedBrick':_head_bedding(p,w,depth,base+h,rise,n)
    p.box(frame,0,0,base-.174,w+.168,depth+.161,.198,.015)
    for j in range(n):
        x=w*((j+.5)/n-.5)
        p.arch(frame,x,-.5*depth,base+h,w/(2*n)-.041,.248,.156,n=17,rise=rise-.041,
               cut=_head_joint(j,n,w/(2*n),base+h,center=x) if joined else None)
def revet(p,w,height,mat='Proconnesian',secondary='Verde',base=0,seed=0):
    """Wall treatment based on mid-height marble cuts, small bands and frieze."""
    if w<.117 or height<.18:return
    q=p.sub(z=base)
    for z,h,m,d in [(0,.315,'MarbleCut',.248),(.312,.157,'Black',.211),(.464,.272,'Chalk',.161),(.728,.091,'Porphyry',.157),(.814,.048,'Giallo',.129)]:
        if z<height:q.box(m,0,.018,z,w-.009,d,min(h,height-z),.013,c=.949,chip=.43,offset=True)
    if height<.871:return
    n=max(1,round(w/1.324))
    for z,top,m,r in [(.851,3.711,mat,.119),(4.06,6.728,secondary,.114),(7.222,8.476,mat,.115)]:
        hh=min(height,top)-z
        if hh<.018:continue
        for j in range(n):
            x=w*((j+.5)/n-.5);sw=w/n-.012
            q.box(m,x,.018,z,sw,.111,hh,.009,c=.92,offset=True)
            if sw>.644 and hh>1.:
                # A matched pair of slabs cut from the same block.
                q.box('Black',x,.087,z+.091,sw-.181,.028,hh-.163,.007,c=.968)
                u,v=matfactors(m)
                tile=['Pavonazzetto','Proconnesian','RedMarble','Proconnesian','Verde'][(seed+j+int(z))%5]
                tint=.865 if tile=='Proconnesian' else .98
                q.box('Giallo',x,.098,z+.12,sw-.223,.021,hh-.217,.006)
                span=sw*.5-.137;d=hh-.276
                xx=.052+.11*((seed+j)%7);yy=.094+.073*(j%5)
                for s in [-1,1]:
                    f=q.sub(x,.112,z+.147)
                    pts=[(0,0,0),(s*span,0,0),(s*span,0,d),(0,0,d)]
                    uv=[(xx,yy+d/v),(xx+span/u,yy+d/v),(xx+span/u,yy),(xx,yy)]
                    if s>0:pts.reverse();uv.reverse()
                    f.face(tile,pts,c=tint,uv=uv)
    for z,h,d,m in [(3.701,.092,.151,'Giallo'),(3.787,.211,.132,'Verde'),(3.998,.083,.173,'MarbleCut'),(6.709,.181,.193,'Black'),(6.882,.263,.142,'Giallo'),(7.129,.113,.226,'Proconnesian'),(8.381,.193,.296,'MarbleCut')]:
        if z<height:q.box(m,0,.017,z,w-.005,d,min(height-z,h),.01,offset=True,c=.91)

def wreath(p,r=1.):
    """Inlaid Chi-type equal arms on the soffit, facing down."""
    for j,m in enumerate(['RedSmalt','BlueSmalt','Smalt','GreenSmalt','GoldVault']):
        p.drum(m,0,0,-.136-j*.008,r*(1.011-j*.074),.187,n=48)
    for i in range(4):
        a=p.sub(a=90*i,k=r)
        # Continue the stepped border across the end of each arm.
        for m,width,z,tip in [('RedSmalt',.15,-.174,.596),('BlueSmalt',.121,-.188,.584),
                              ('GoldVault',.087,-.196,.572)]:
            xy=[(-width*.67,-.031),(width*.67,-.031),(width,tip),(-width,tip)]
            a.floorpoly(m,xy,z+.06,.06)
    p.drum('RedSmalt',0,0,-.235,.144*r,.093,n=20)
    p.drum('GoldVault',0,0,-.236,.099*r,.093,n=20)
def braided_frieze():
    """Acanthus tendrils in the soffit of an inner transverse arch."""
    p=Frame(Piece('Pomegranate',df=False))
    for s in (-1,1):
        x=0;y=0
        for j in range(21):
            a=j*pi*1.823/20
            t=(.183-.107*j/20)
            rx=s*(.261-t*cos(a));rz=.004+t*sin(a)
            if j:p.rod('GoldVault',(x,.031,y),(rx,.031,rz),.026,n=6)
            x=rx;y=rz
        p.rod('RedSmalt',(x,.036,y),(x,.071,y),.039,n=9)
        p.profile('Giallo',[(s*.053,.018),(s*.203,-.195),(s*.089,-.18),(s*.016,-.031)],.03,.039)
    p.profile('Proconnesian',[(0,-.093),(.078,.082),(0,.219),(-.078,.082)],.033,.069)
    p.rod('GreenSmalt',(0,.054,.056),(0,.088,.056),.039,n=9)
    p.mesh.save(False)
def festoon(p,w,z,trim='BlueSmalt',scale=1.):
    r=p.sub(0,.023,z)
    r.box(trim,0,.023,0,w+.022,.156,.512*scale,.011)
    for d in [-.022,.476]:
        r.box('Giallo',0,.063,d*scale,w+.022,.147,.056*scale,.014)
    n=max(1,round(w/(scale*.937)))
    for i in range(n):
        r.instance('Pomegranate',w*((i+.5)/n-.5),.085,.262*scale,k=(w/n*.977,scale,scale),limit=48.)
def royal_wall():
    p=Frame(Piece('ImperialWall'),WEST,0,0,90)
    q=p.sub(mesh=Piece('ImperialWallProxy','Proxy'))
    t=.5*WALL_IN
    last=-35.763
    spaces=[]
    for j,x in enumerate(INNER):
        k=abs(j-4)
        w,h,kind,opened=[(3.694,6.77,'Central',True),(2.102,4.823,'RoyalSide',False),(2.286,4.902,'SouthSanctuary',True),(1.979,4.44,'WestB',False),(2.204,4.611,'WestC',True)][k]
        a=p.sub(x,0);b=q.sub(x,0)
        opening(a,b,w,h,WALL_IN,opened,kind,'BronzeDoor' if k==0 else 'Pavonazzetto',k==0)
        a.box('MarbleCut',0,0,h,w+.022,WALL_IN,ROOF-h+.498,c=.942)
        spaces.append((last,x-w*.5))
        last=x+w*.5
        if k!=0:
            for s in [-1,1]:
                a1=a.sub(0,(t+.014)*s,0,180 if s<0 else 0)
                a1.box('Pavonazzetto',0,.041,h+.392,w+.438,.134,7.971-h,.009,c=.94,offset=True)
                a1.box('Verde',0,.123,h+1.044,w+.236,.092,7.132-h,.008,c=.892)
                a1.box('Proconnesian',0,.172,h+1.14,w+.043,.04,6.882-h,.006,c=.931,offset=True)
                rosette(a1,0,.196,6.762,.491,'Verde','Giallo',8)
        else:
            a.box('Pavonazzetto',0,t+.114,7.618,5.736,.371,.726,.016,c=.956)
            festoon(a.sub(0,t+.216),5.643,7.697,scale=1.)
            a1=a.sub(0,-t,0,180)
            # From the nave, one lintel and a continuous entablature
            # tie the central bay to the two side doors.
            a1.box('Porphyry',0,.061,7.549,5.036,.176,.388,.017)
            bands(a1,5.367,7.911,.162,.398,1.192)
            a1.box('GoldVault',0,.032,8.222,5.560,.119,4.851)
            rosette(a1,0,.07,10.416,1.472,'Smalt','Verde',12)
    spaces.append((last,35.763))
    for j,(x1,x2) in enumerate(spaces):
        u=.5*(x1+x2);w=x2-x1
        a=p.sub(u,0)
        a.box('PaleBrick',0,0,-.219,w+.023,WALL_IN,ROOF+.692,c=.961)
        q.box('Collision',u,0,-.217,w,WALL_IN+.181,ROOF+.62)
        for sign in [-1,1]:
            revet(a.sub(0,t*sign,0,0 if sign>0 else 180),w,8.273 if sign<0 else 8.566,'Proconnesian','Pavonazzetto',seed=j)
        if j in (4,5):
            panel(a,0,t+.109,2.514,1.247,2.387,'Chalk','Porphyry','Proconnesian')
            rosette(a,0,t+.209,3.626,.307,'Verde','Giallo')
    for i,x in enumerate(CENTRES):
        k=abs(i-4)
        w=7.16 if k<2 else 6.63 if k<4 else 6.289
        a=p.sub(x,t)
        if k==0:
            mosaic.lunette(a,'RoyalLunette',.054,8.351,w+.23,.194,4.701,8.462,2.662,2.809)
        else:
            a.box('GoldVault',0,.054,8.351,w+.23,.194,4.701)
            a.box('GoldVault',0,.041,8.341,w+.1,.198,.862)
            festoon(a.sub(0,.098),w,7.896)
            a.arch('RedSmalt',0,.172,8.531,w*.5-.858,.109,.149,n=22,rise=3.236)
            a.arch('BlueSmalt',0,.19,8.531,w*.5-.732,.107,.119,n=22,rise=3.361)
            rosette(a,0,.126,9.958,.656,'Smalt','BlueSmalt',10)
        if k==0:continue
        a.box('GoldVault',0,-WALL_IN-.028,8.302,w+.234,.079,4.821)
    # All panels on this face share one springing datum. The central
    # field lies just in front, with the outer return under its frieze.
    p.box('GoldVault',0,-t-.012,8.279,71.554,.091,4.868)
    p.box('Proconnesian',0,-t-.119,8.246,71.528,.282,.168,.013)
    p.box('Black',0,-t-.088,8.399,71.484,.228,.069,.009)
    p.box('Giallo',0,-t-.116,8.456,71.493,.316,.123,.016)
    p.mesh.save();q.mesh.save()
def western_screen():
    p=Frame(Piece('WestScreen'),SCREEN,0,0,90)
    q=p.sub(mesh=Piece('WestScreenProxy','Proxy'))
    slabs=[(-35.75,-HALF),(HALF,35.75)]
    for a,b in zip([-HALF]+[(i+j)*.5 for i,j in zip(CENTRES,CENTRES[1:])],[(i+j)*.5 for i,j in zip(CENTRES,CENTRES[1:])]+[HALF]):
        x=min(CENTRES,key=lambda u:abs(u-.5*(a+b)))
        w=b-a;k=abs(CENTRES.index(x)-4)
        door_here=x in FIVE
        pw=3.361 if k==0 else 2.704 if door_here else 0
        h=5.771 if k==0 else 4.473 if door_here else -1
        r=p.sub(x,0);s=q.sub(x,0)
        mid=8.583
        # The end bays meet a steeper groin at the inside shoulder.
        opening_width=w-1.923-(.37 if k==4 else 0.)
        if door_here:
            opening(r,s,pw,h,WALL_MID,True,'CentreScreen' if k==0 else 'PanelledScreen','Verde')
            r.box('MarbleCut',0,0,h,pw+.044,WALL_MID,mid-h+.037)
            revet(r.sub(0,-WALL_MID*.5,0,180),pw,mid-h-.781,'Proconnesian','Verde',base=h+.737,seed=k)
            slabs.extend([(a,x-.5*pw),(x+.5*pw,b)])
        else:slabs.append((a,b))
        r.box('PaleBrick',0,0,mid-1.952,w+.116,WALL_MID,1.971)
        for side in [-1,1]:
            c=r.sub(side*(w-opening_width)*.25+side*opening_width*.5,0)
            c.box('PaleBrick',0,0,mid-.019,(w-opening_width)*.5+.231,WALL_MID,ROOF-mid+.392)
            c.box('GoldVault',0,-.5*WALL_MID-.033,mid-.027,(w-opening_width)*.5+.222,.155,ROOF-mid+.263)
        # Lift only the sill and breast. The arches still fit under the
        # groins, the door lintels and marble band stay on their old levels.
        sill=9.714
        r.box('PaleBrick',0,0,mid,opening_width+.033,WALL_MID,sill-mid)
        r.box('GoldVault',0,-.5*WALL_MID-.028,mid-.027,opening_width+.012,.139,sill-mid-.121)
        shell.large_light(r,opening_width,WALL_MID,sill,10.578,1.534 if k==4 else 1.678,ROOF+.33,3,'PaleBrick')
        for side in [-1,1]:
            f=r.sub(0,.5*WALL_MID*side,0,0 if side>0 else 180)
            bands(f,w+.143,8.195,0,.389,.93)
            if side==-1:festoon(f,w+.149,7.666,'RedSmalt',.968)
    for j,(a,b) in enumerate(slabs):
        w=b-a;u=(a+b)*.5
        h=8.579 if abs(u)<HALF else ROOF+.48
        p.box('PaleBrick',u,0,-.322,w+.005,WALL_MID,h+.322)
        q.box('Collision',u,0,-.322,w,WALL_MID+.173,h+.322)
        revet(p.sub(u,-WALL_MID*.5,0,180),w,8.45,'Proconnesian','RedMarble',seed=j)
        revet(p.sub(u,WALL_MID*.5),w,6.476,'Pavonazzetto','Giallo',seed=j)
    p.mesh.save();q.mesh.save()
def western_face():
    p=Frame(Piece('EntranceFront'),FACE,0,0,90);q=p.sub(mesh=Piece('EntranceFrontWalk','Proxy'))
    for j,x in enumerate(CENTRES):
        k=abs(j-4)
        w=7.14 if k<=1 else 6.509 if k<4 else 7.632
        left=-35.661 if j==0 else (CENTRES[j-1]+x)*.5
        right=35.661 if j==len(CENTRES)-1 else (CENTRES[j+1]+x)*.5
        width=right-left
        a=p.sub(x,0);b=q.sub(x,0)
        t=WALL_OUT*.5
        if k in [0,2,4]:
            span=3.348 if k==0 else 2.897
            height=4.571 if not k else 4.112
            opening(a,b,span,height,WALL_OUT,True,'CourtMiddle' if k==0 else 'CourtWing','Pavonazzetto',False,external=True)
            a.box('PaleBrick',0,0,height,span+.016,WALL_OUT,8.822-height)
            panels=[(left,x-span*.5),(x+span*.5,right)]
            shell.ringwork(a,0,t+.014,height+.867,span*.5+.238,1.478,.251,.513,'PaleBrick')
            if k in (2,4):
                shell.repair(a,-.157,t+.006,7.282,2.245,.716,'LimeChips')
        else:
            span=4.662 if k==1 else 4.231
            shell.large_light(a,span,WALL_OUT,1.364,5.313,2.165,8.827,3,'OldBrick','Proconnesian')
            a.box('LeadStone',0,0,-.237,span+.028,WALL_OUT,1.607)
            b.box('Collision',0,0,-.276,span,WALL_OUT+.123,1.877)
            panels=[(left,x-span*.5),(x+span*.5,right)]
            for side in [-1,1]:revet(a.sub(0,t*side,0,180 if side<0 else 0),span,1.258,'Proconnesian','Verde',seed=j)
        for lo,hi in panels:
            u=.5*(lo+hi);size=hi-lo
            p.box('PaleBrick',u,0,-.314,size+.009,WALL_OUT,9.158,c=.9)
            q.box('Collision',u,0,-.338,size,WALL_OUT+.103,9.678)
            revet(p.sub(u,-t,0,180),size,6.711,'MarbleCut','Giallo',seed=j)
            # Remnants of marble facing on the lower entrance wall.
            ff=p.sub(u,t)
            shell.ashlar(ff,size,.021,-.227,2,.464,.214,1)
            if size>.68:
                n=max(1,round(size/1.384))
                for s in range(n):
                    at=(s+.5-n*.5)*size/n
                    ff.box('Pavonazzetto' if (s+j)%5==0 else 'Proconnesian',at,.016,.684,size/n-.012,.132,3.164,.012,c=.819,chip=.817,offset=True)
                shell.ledge(ff,size,.079,3.821,.216,.164,'Verde')
                shell.ledge(ff,size,.079,3.976,.194,.107,'MarbleCut')
                shell.fabric(ff,size,.005,4.211,8.408,j+round(u*19.),.84)
    shell.west_fliers(p,q)
    shell.west_lead(p)
    p.mesh.save();q.mesh.save()

def paved_hall():
    p=Frame(Piece('NarthexPavement'))
    q=p.sub(mesh=Piece('NarthexFloor','Proxy'))
    x0=FACE-.351;x1=WEST+1.121
    patterned_square(p,q,.5*(x0+x1),0,FLOOR,x1-x0,71.801,3.068,'Proconnesian','Black')
    for x,d in [(HALL_X,8.109),(.5*(FACE+SCREEN),6.388)]:
        for side in [-1,1]:
            for w,dy,z,m in [(.831,.471,.003,'Black'),(.766,.471,.008,'Verde'),(.521,.471,.011,'MarbleCut'),(.076,.636,.013,'Porphyry')]:
                for j in range(15):
                    p.slab(m,x+side*(d*.5-dy),(j-7)*4.041,z,w,4.035,.073,.003,c=.91,offset=True)
        for v in [0.,-14.207,14.207,-27.184,27.184]:
            p.slab('Black',x,v,.018,d-1.03,.536,.128,.005)
            p.slab('Pavonazzetto',x,v,.021,d-.981,.463,.091,.006,c=.936,offset=True)
            for k in range(3):
                r=[.976,.864,.741][k]
                p.drum(['Porphyry','Giallo','Verde'][k],x,v,.003,r,.031+.003*k,32,b=.01)
            for k in range(12):
                a=p.sub(x,v,.021,30*k)
                a.floorpoly('Giallo',[(.202,0),(.484,-.069),(.679,0),(.472,.071)],.022,.01)
            p.drum('Chalk',x,v,.017,.182,.033,18,b=.009)
    p.mesh.save();q.mesh.save()
def endwalls():
    # Two short vestibules feed the vaulted hall. Donor panel over the doorway
    # into the inner narthex, on the side seen from the south vestibule.
    p=Frame(Piece('SouthPorch'));q=Frame(Piece('PorchPassage','Proxy'))
    for side in [-1,1]:
        angle=0 if side==1 else 180
        for x1,x2 in ((SCREEN+.053,WEST-.054),(FACE-.472,SCREEN-.593)):
            inner=x1>SCREEN
            w=x2-x1;mid=.5*(x1+x2)
            a=p.sub(mid,side*PORTAL_Y,0,angle);b=q.sub(mid,side*PORTAL_Y,0,angle)
            wdoor=3.368 if inner else 2.311
            h=5.058 if inner else 3.811
            ht=13.331 if inner else 8.886
            opening(a,b,wdoor,h,1.232,inner or side==1,'ImperialPassage' if inner else 'GuardHouse','Verde',False,external=True)
            a.box('PaleBrick',0,0,h,wdoor+.064,1.232,ht-h)
            for s in [-1,1]:
                tw=(w-wdoor)*.5
                u=s*(wdoor*.5+tw*.5)
                a.box('PaleBrick',u,0,-.49,tw+.017,1.232,ht+.49)
                b.box('Collision',u,0,-.45,tw,1.271,ht+.46)
                revet(a.sub(u,-.614,0,180),tw,h+.716,'Proconnesian','Verde',seed=s+2*side)
                shell.fabric(a.sub(u,.616),tw,0,1.339,ht-.3,side*33+round(u*7))
                shell.ashlar(a.sub(u,.634),tw,0,1.173,1,.571)
                a.box('Blocks',u,.597,-.31,tw+.034,.278,1.462,.019)
            if inner:
                for s in [-1,1]:blind_arch(a,s*2.01,.628,8.579,2.887,3.086,'OldBrick','Glass',2,True)
            shell.ledge(a,w,.613,ht-.324,.521,.223)
            if inner:
                c=a.sub(0,-4.272)
                f=b.sub(0,-4.272)
                wid=3.011
                opening(c,f,wid,5.017,1.058,True,'BeautifulDoor','BronzeDoor',False)
                c.box('OldBrick',0,0,5.017,wid+.134,1.058,ht-5.017)
                for s in (-1,1):
                    width=.5*(w-wid);u=s*(width+wid)*.5
                    c.box('OldBrick',u,0,-.187,width+.021,1.058,ht+.192)
                    f.box('Collision',u,0,-.224,width,1.202,ht+.221)
                    revet(c.sub(u,.527),width,6.266 if side==1 else 6.738,'Pavonazzetto','RedMarble',seed=1+s)
                    revet(c.sub(u,-.527,0,180),width,8.527,'Proconnesian','Verde',seed=side)
                if side==1:
                    donors.build(c,w)
                else:
                    c.box('GoldVault',0,.516,5.823,w,.118,6.574)
                    rosette(c,0,.607,8.371,1.237,'Proconnesian','Verde')
                    c.arch('BlueSmalt',0,.713,6.49,3.227,.274,.119,n=36,rise=3.322)
                    c.arch('GoldVault',0,.731,6.49,3.349,.316,.164,n=36,rise=3.444)
                c.box('GoldVault',0,-.516,8.212,w,.124,4.978)
                if side==1:festoon(c.sub(0,.492),w-.474,5.832,scale=.82)
                else:festoon(c.sub(0,.517),w-.474,5.846)
                festoon(c.sub(0,-.518,0,180),w-.429,7.797,'RedSmalt')
                vault(c.sub(0,1.948),8.431,3.361,7.513,3.092,'GoldVault','BlueSmalt')
                if side==1:lamp(c.pt(0,2.94,8.13),'SkyFill',49,685,4830)
                else:lamp(c.pt(0,1.65,7.909),'SkyFill',87,724,4510)
                for s in [-1,1]:
                    hang(a,s*2.49,-1.58,10.84,3.127,'Lamp_SilverDish',.481)
    p.mesh.save();q.mesh.save()
def hall_vaults():
    from bridge import hall_skin
    hall_skin()
    p=Frame(Piece('NarthexCrown'))
    for shift in [0,1]:
        inner=shift==0
        width=WEST-SCREEN if inner else SCREEN-FACE
        dx=HALL_X if inner else .5*(SCREEN+FACE)
        a=p.sub(dx,0)
        h=8.45 if inner else 6.166
        rise=3.713 if inner else 2.219
        w=width-1.344
        b=.822 if inner else .552
        axes=[-30.85]+[(l+r)*.5 for l,r in zip(CENTRES,CENTRES[1:])]+[30.85]
        for j,(x0,x1) in enumerate(zip(axes,axes[1:])):
            k=abs(j-4)
            y=.5*(x0+x1)
            d=x1-x0
            f=a.sub(0,y)
            if not inner:vault(f,w,d,h,rise,'Ivory','Limestone',19)
            if inner or j%2==0:
                ceiling=h+rise
                for side in [-1,1]:
                    x=side*(w*.5-1.242)
                    v=y if k%2==1 else y+2.376*(side if k==0 else (-1 if y>0 else 1))
                    hang(a,x,v,ceiling,3.471 if inner else 3.327,'Lamp_SilverDish' if inner else 'Lamp_GlassSingle',.859 if side==1 or j%2==0 else 0)
            if j%2==0:
                lamp(f.pt(0,0,7.36 if inner else 5.016),'SkyFill',206 if inner else 147,1081 if inner else 916,4470 if inner else 5100)
        if inner:continue
        for j,y in enumerate(axes):
            a.spandrel('GoldVault' if inner else 'Milk',0,y,h,w*.5,b,h+rise+.379,n=24,rise=rise-.397)
            a.arch('BlueSmalt' if inner else 'Proconnesian',0,y,h,w*.5-.133,b+.039,.158,n=32,rise=rise-.481)
            for sign in [-1,1]:
                a.arch('Smalt' if inner else 'MarbleCut',0,y+sign*(b*.5-.044),h,w*.5-.187,.073,.131,n=32,rise=rise-.527)
        if not inner:
            for side in [-1,1]:vault(a.sub(0,32.637*side),w,3.938,6.291,2.163,'Milk','Proconnesian')
    p.mesh.save()
def west_upper():
    p=Frame(Piece('UpperWesternWindows'),SCREEN,0,0,90)
    shell.west_lights(p,CENTRES)
    p.mesh.save()

def doors_tests():
    inspection('Doors',[
        stop('AcrossCourt',-90.72,-6.862,0,15,6,1.92),
        stop('WesternArches',-64.77,2.81,0,13,-15,1.43),
        stop('SunOnBronze',-57.978,1.21,0,9,-19,1.36),
        stop('Procession',-52.607,0,0,13,0,1.81),
        stop('Veils',-50.43,.79,0,16,10,1.69),
        stop('ImperialGate',-46.556,.013,0,32,0,1.91),
        stop('Christ',-43.326,0.,0,53,0,1.79),
        stop('InnerHall',-43.605,12.132,0,13,-92,1.769),
        stop('Crown',-43.29,-5.519,0,72,87,1.323),
        stop('Portrait',-43.182,34.132,0,58,-91,1.428),
        stop('Window',-50.015,-6.559,0,10,175,1.1),
        stop('ByLamp',-43.37,18.481,0.,7,-90,2.65,True,True)])
    inspection('Thresholds',[
        stop('West',-69.941,0.,0,14,0,1.51),
        stop('Arch',-59.049,0.,0,9,0,1.11,False),
        stop('Outside',-51.947,0.,0,9,0,1.413,False),
        stop('Inner',-43.21,0.,0,28,0,1.52,False),
        stop('Corridor',-43.249,16.66,0.,7,90,1.27,False),
        stop('Vestibule',-43.248,33.336,0.,56,-92,1.49,False),
        stop('Exit',-43.244,39.078,0.,12,-91,1.19,False),
        stop('_Garden',-43.24,55.147,0.,0,92,.01,False),
        stop('Gate',-42.376,66.715,-.315,11,86,1.3,False),
        stop('Square',-42.375,79.,-.32,36,125,1.46,False)])
def narthex():
    shell.register_glass()
    masterpiece();braided_frieze();paved_hall();royal_wall();western_screen();western_face()
    endwalls();hall_vaults();west_upper();doors_tests()
