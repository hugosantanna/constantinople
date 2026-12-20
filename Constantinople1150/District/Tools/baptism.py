"""Southwestern precinct. A late antique octagon within a square,
with four corner niches and a small apse. The lost finishes are conjectural.
See District/Notes/Research and the project historical source register.
"""
from eastern import *
from narthex import wreath,grille,festoon
from finishes import marble
from shapely.geometry import Polygon,MultiPolygon,Point,LineString,box as rectangle
from shapely import affinity
from shapely.geometry.polygon import orient
def polygons(s):
    if s.is_empty:return
    if isinstance(s,Polygon):yield orient(s,1)
    elif hasattr(s,'geoms'):
        for g in s.geoms:yield from polygons(g)
def hplane(p,m,shape,z,back=False,c=.937):
    for poly in polygons(shape):
        rings=[np.array(r.coords,dtype='f8')[:-1,:2] for r in (poly.exterior,*poly.interiors)]
        coords=np.vstack(rings)
        end=np.cumsum([len(r) for r in rings]).astype('u4')
        idx=earcut.triangulate_float64(coords,end).reshape(-1,3)
        pts=[(x,y,z) for x,y in coords]
        for tri in (idx[:,::-1] if back else idx):
            p.face(m,[pts[i] for i in tri],c)
def pierced(p,m,shape,z0,z1,c=.87):
    # Vertical extrusions include true concavities and punched-through
    # holes. U is the unrolled distance around each component.
    if shape.is_empty:return
    sx,sy=matfactors(m)
    for poly in polygons(shape):
        for ring in (poly.exterior,*poly.interiors):
            coords=list(ring.coords);d=0.
            for A,B in zip(coords,coords[1:]):
                r=dist(A,B)
                if r<1e-6:continue
                p.face(m,[(*A,z0),(*B,z0),(*B,z1),(*A,z1)],c,[(d/sx,-z0/sy),((d+r)/sx,-z0/sy),((d+r)/sx,-z1/sy),(d/sx,-z1/sy)])
                d+=r
        hplane(p,m,poly,z0,True,c)
        hplane(p,m,poly,z1,False,c)
def disc(r,x=0.,y=0.,n=20):
    return Point(x,y).buffer(r,quad_segs=n)
def regular(r,n=8,a=22.5):
    return Polygon([(r*cos(radians(a)+j*tau/n),r*sin(radians(a)+j*tau/n)) for j in range(n)])
def font():
    # Modelled on the font illustrated in Lethaby & Swainson fig.10.
    # Overall size of the model is about 2.50 × 1.87 × 1.37 m.
    marble('Cipollino','cipollino_verde',(3.062,3.062))
    clone('FontStone','Chalk',[.951,.971,1.],rough=1.217,fine=True)
    p=Frame(Piece('MarbleFont'))
    outer=disc(.932,n=32).union(disc(.654,.593,n=22)).union(disc(.654,-.593,n=22))
    outer=outer.buffer(.087,quad_segs=7).buffer(-.087,quad_segs=7).simplify(.0011)
    bore=disc(.517,n=26).union(rectangle(-.811,-.288,1.057,.288)).union(disc(.294,-.801))
    # A lower round well narrows behind the last of three steps.
    # The stepped cavity has a small round drain. Wall UV heights are in
    # local coordinates so the veins continue across the steps and rim.
    inside=disc(.517,n=26)
    outside=outer.buffer(.002,quad_segs=4).simplify(.001)
    pierced(p,'Proconnesian',outer.buffer(-.019,quad_segs=3),-.013,.069,.746)
    pierced(p,'FontStone',outside,.069,.213,.899)
    p.drum('Black',0,0,.207,.037,.011,19,c=.478)
    p.ring('Bronze',0,0,.215,.036,.003,20,5)
    def stone(level,cut):
        low,hi=level
        pierced(p,'FontStone',outside.difference(cut),low,hi,.914)
    left=rectangle(-.811,-.288,.452,.288).union(disc(.294,-.801))
    stone((.213,.462),inside)
    stone((.462,.755),inside.union(left).union(rectangle(0,-.288,.651,.288)))
    stone((.755,1.027),inside.union(left).union(rectangle(0,-.288,.853,.288)))
    stone((1.027,1.338),bore)
    pierced(p,'FontStone',outer.difference(bore.buffer(.002)),1.338,1.349,.92)
    pierced(p,'FontStone',outer.buffer(-.003).difference(bore.buffer(.005)),1.349,1.354,.936)
    pierced(p,'FontStone',outer.buffer(-.009).difference(bore.buffer(.009)),1.354,1.357,.954)
    pierced(p,'FontStone',outer.buffer(-.014).difference(bore.buffer(.014)),1.357,1.359,.966)
    for d in [53.,72.,90.,108.,127.,236.]:
        a=p.sub(a=d-90).sub(0,.751,1.36)
        outline=[(-.018,-.111),(.018,-.111),(.018,-.014),(.069,-.014),(.069,.016),(.018,.016),(.018,.067),(-.018,.067),(-.018,.016),(-.069,.016),(-.069,-.014),(-.018,-.014)]
        for i,m in enumerate(['Bedrock','FontStone']):
            f=.986-i*.254
            a.floorpoly(m,[(u*f,v*f) for u,v in outline],.0026*i,.009,c=.527+.209*i)
    for d in [-90,90]:
        a=p.sub(a=d-90).sub(0,.511)
        a.box('Bronze',0,-.011,.893,.048,.024,.233,.004,c=.873)
        a.box('Bronze',0,-.012,1.011,.193,.023,.046,.003,c=.864)
    p.mesh.save(False)
    # A translucent surface must never force the entire font off Nanite.
    p=Frame(Piece('WaterInFont',cast=False,df=False,nanite=False))
    hplane(p,'Jet',inside.union(left).union(rectangle(0,-.288,.648,.288)),.617,c=.821)
    p.mesh.save(False)
    return outside


def font_seat(p,q,x,y,z,yaw=0):
    # The shared bench base stops short of the bevelled seat. Cover the
    # overhang only at knee height, following the cut of the marble slab.
    sitting(p,q,x,y,z,yaw)
    q.sub(x,y,z,yaw).box('Collision',0,0,.385,2.163,.646,.139,.018)


def room_panels(p,q,width,height,*args,**kwargs):
    # Lower marble courses project further than the polished wall.
    revet(p,width,height,*args,**kwargs)
    q.box('Collision',0,.065,-.05,width,.164,.369)
    q.box('Collision',0,.054,.26,width,.148,height-.26)


def reveal(p,q,y,z,r,soffit,trim='Verde',stone='Pavonazzetto',phase=0):
    # Recess with a semi-cylindrical soffit, set outwards along local Y.
    a,b=inset(p,q,0,y)
    # The stone bands stand 57 mm in front of the curved backing.
    # Match their thirty chords, leaving the front of the niche open.
    edge=disc(r+.074,n=15).difference(disc(r-.061,n=15))
    pierced(b,'Collision',edge.intersection(rectangle(-r-1,0,r+1,r+1)),-.05,z,1.)
    a.lathe(stone,0,0,0,[(z,r),(1.113,r),(.278,r-.004),(.033,r-.007)],44,c=.834,caps=False,a=0,span=180,phase=phase)
    for z0,width,m in [(.211,.156,'Black'),(.334,.09,'Giallo'),(.43,.264,'Proconnesian'),(z-.321,.117,'Giallo'),(z-.201,.236,trim)]:
        a.lathe(m,0,0,0,[(z0+width,r-.009),(z0+width*.737,r-.057),(z0,r-.057),(z0,r+.053)],30,c=.842,caps=False,a=0,span=180)
    curved_cap(a,z,r,soffit,38,16,'OldBrick','GoldVault',0.,180.,.179)
    # Thin arcs follow the conch. Bands diminish towards the crown.
    for i in range(9):
        angle=radians(2.+22.*i)
        for j in range(14):
            def vertex(j,u):
                t=j*pi/32.
                ang=angle+u
                return ((r-.024)*cos(t)*cos(ang),(r-.024)*cos(t)*sin(ang),z+(soffit-.024)*sin(t))
            for x0,x1,m in [(-.021,-.011,'RedSmalt'),(-.011,.011,'BlueSmalt'),(.011,.021,'RedSmalt')]:
                a.face(m,[vertex(j,x0),vertex(j+1,x0),vertex(j+1,x1),vertex(j,x1)])
    for i in range(8):
        u=pi*(i+.5)/8
        for j in range(19):
            def petal(j):
                phi=j*tau/19
                v=u+.077*cos(phi)*(1.+.219*cos(4*phi))
                t=.314+.111*sin(phi)*(1.+.219*cos(4*phi))
                return ((r-.031)*cos(t)*cos(v),(r-.031)*cos(t)*sin(v),z+(soffit-.031)*sin(t))
            pt=((r-.029)*cos(.314)*cos(u),(r-.029)*cos(.314)*sin(u),z+(soffit-.029)*sin(.314))
            a.face('GreenSmalt' if i%2 else 'BlueSmalt',[pt,petal(j+1),petal(j)],.923)
            a.rod('Gilt',petal(j),petal(j+1),.01,n=5)
    a.arch(trim,0,-.066,z,r,.316,.263,n=32,rise=soffit)
    a.arch('Chalk',0,-.036,z,r+.236,.267,.117,n=31,rise=soffit+.236)
    for side in [-1,1]:
        a.drum('Verde',side*(r+.079),-.078,.057,.176,z-.117,n=14,b=.031)
        a.box('Proconnesian',(r+.081)*side,-.086,z-.236,.423,.453,.289,.016,c=.884)
        a.drum('Chalk',side*(r+.082),-.067,.011,.25,.293,n=14,b=.021)
        b.drum('Collision',side*(r+.079),-.078,-.05,.18,z,n=14)
        b.drum('Collision',side*(r+.082),-.067,-.05,.254,.356,n=14)
    for j in range(9):
        v=(j+1)*18
        f=a.sub(a=v-90).sub(0,r-.004,0,180)
        f.box('Black',0,.001,.675,.017,.027,z-1.011,.002,c=.747)
# All four triple lights keep the same spring line. Only the two faces
# over the sloping roofs need higher sills. Order follows the local frames.
FONT_SILLS=(6.274,6.866,6.274,6.866)
FONT_SPRING=7.718

def lower_facing_collision(b,i,D,W,R):
    # The visitor touches the projecting limestone at shoulder height.
    # Follow each change in depth with a solid return to the wall. Carry
    # the sills down to the pavement so the camera boom cannot get behind
    # them. Keep the north and west openings clear between the jambs.
    def face(x,width,depth,top,wall=D):
        b.box('Collision',x,wall+depth*.5-.005,-.35,width,depth+.01,top+.35)

    for sign in (-1,1):
        face(sign*(D+W*.5)*.5,D-W*.5+.036,.133,2.43)
        face(sign*(D-.286),.614,.194,2.42)
        face(sign*4.411,2.505,.393,1.566)
        face(sign*4.411,2.358,.298,2.43)
        if i in (1,2):
            for x,width,reach in ((1.382,.420,.114),(1.347,.350,.194),
                                  (1.306,.268,.231),(1.286,.228,.266),
                                  (1.244,.164,.314)):
                b.box('Collision',sign*x,(D+R)*.5,-.35,width,D-R+2*reach,3.74)

    if i==0:
        face(0,W+.21,.14,1.16)
        face(0,3.731,.335,2.43)
        for sign in (-1,1):
            b.drum('Collision',sign*3.137/6.,D+.31,-.35,.116,2.78,n=12)
    elif i==3:
        # The three outer faces of the projecting apse have stone courses
        # and a twin recess on the end face, beyond the corner collision.
        for sign in (-1,1):
            b.box('Collision',sign*2.778,R+1.54,-.35,.098,3.067,2.46)
        face(0,5.654,.09,2.11,R+2.979)
        face(0,3.272,.309,2.43,R+2.979)
        b.drum('Collision',0,R+3.263,-.35,.116,2.78,n=12)


def baptism_room():
    outline=font()
    x,y=-29.182,50.803
    p,q=point_pair('SouthOctagon',x,y,-.009)
    D=7.602;R=6.322
    W=2.*R*tan(pi/8)
    # Extrude the four haunches between the square shell and the octagon.
    # At low level the diagonals are punctured by semi-circular niches.
    sq=rectangle(-D,-D,D,D)
    inner=regular(R/cos(pi/8))
    corners=sq.difference(inner)
    w=.967
    blocks=corners.difference(rectangle(-W*.5-.012,-D-.02,W*.5+.012,D+.02)).difference(rectangle(-D-.02,-W*.5-.012,D+.02,W*.5+.012))
    notched=blocks
    for i in range(4):
        angle=45+i*90
        u,v=rot(0,R-.041,angle)
        notched=notched.difference(disc(1.896,u,v,24))
    pierced(p,'PaleBrick',notched,-.533,5.421,.917)
    pierced(q,'Collision',notched,-.563,5.54,1.)
    # Bridge the corner cavities with upper masonry above the small half domes.
    pierced(p,'PaleBrick',blocks,5.402,9.424,.927)
    for i in range(4):
        a,b=inset(p,q,0,0.,0.,45.+90*i)
        reveal(a,b,R-.056,3.542,1.883,1.787,'Giallo','Cipollino' if i%2==0 else 'Proconnesian',.193*i)
        for s in [-1,1]:
            f,g=inset(a,b,s*2.309,R-.014,0.,180)
            room_panels(f,g,.567,5.431,'Chalk','Giallo',seed=i+3)
        if i%2==1:
            standard(a,b,0,R+.613,-.012,i*90,.532)
        else:
            font_seat(a,b,0,R+1.087,-.016,180)
        p.mesh.flush()
    # Four rectangular faces, including north and west portals and the
    # connection to a shallow eastern apse. The windows are true openings.
    d=D-R
    for i in range(4):
        a,b=inset(p,q,0,0.,0.,i*90.)
        mid=.5*(R+D)
        f,g=inset(a,b,0,mid)
        if i in (1,2):
            opening(f,g,2.448,3.39,d,True,'SideOfFont','Pavonazzetto',False,external=True)
            f.box('Ivory',0,0,3.371,2.476,d,2.863,c=.854)
            for s in [-1,1]:
                dx=(W-2.448)*.5
                f.box('Ivory',s*(W+2.448)*.25,0,-.389,dx+.114,d,6.618,c=.866)
                g.box('Collision',s*(W+2.448)*.25,0,-.523,dx+.084,d,6.648)
                face,back=inset(f,g,s*(W+2.448)*.25,-.5*d,0,180)
                room_panels(face,back,dx,5.66,'Pavonazzetto','Giallo',seed=i+s)
            f.slab('MarbleCut',0,0,.042,2.488,d+.933,.173,.018,c=.91,chip=.862)
            g.slab('Collision',0,0,.043,2.494,d+.927,.191)
            rosette(f.sub(a=180),0,.5*d+.013,5.143,.606,'Giallo','Verde')
        elif i==0:
            f.box('Ivory',0,0,-.496,W+.128,d,6.725,c=.867)
            g.box('Collision',0,0,-.555,W+.084,d,6.814)
            face,back=inset(f,g,0,-.5*d,0,180)
            room_panels(face,back,W,5.836,'Giallo','Verde',seed=21)
            a.box('Blocks',0,D,-.367,W+.194,.267,1.432,.018,c=.852)
            blind_arch(a,0,D+.088,1.79,3.137,3.331,'OldBrick','Dark',3,True)
        else:
            # The apse is rectangular on the exterior. The excavation
            # report explicitly distinguishes this from a curved shell.
            d0=2.259
            reveal(a,b,R,3.643,d0,2.032,'Verde','Pavonazzetto',.22)
            plan=rectangle(-2.736,R+.018,2.736,R+2.979)
            pierced(a,'OldBrick',plan.difference(disc(d0+.018,0,R,31)),-.713,5.96,.911)
            pierced(b,'Collision',plan.difference(disc(d0,0,R,24)),-.543,5.77)
            # Two low limestone courses exposed at the shoulders of the
            # apse return toward the nave beyond the brick backing.
            for sign in (-1,1):
                for base in (.685,1.851):
                    b.box('Collision',sign*2.562,R+.003,base-.005,.528,.150,.203)
            for j in range(5):
                pierced(a,'Limestone',plan.buffer(.085,join_style=2).difference(disc(d0+.045,0,R)),.685+j*1.166,.878+j*1.166,.852)
            blind_arch(a,0,R+3.041,1.811,2.676,2.97,'RedBrick','Battered',2,True)
            a.box('OldBrick',0,R+1.513,5.754,5.482,2.989,.403,.009,c=.833)
            a.box('Cream',0,R+1.553,6.063,5.827,3.168,.213,.019,c=.949)
            # The lead over the rectangular apse dies into masonry below
            # the sill. Its old high edge ran more than a metre into the bay.
            rear,lip=D-.052,R+3.425
            tiled_slope(a,'Lead',0,(rear+lip)*.5,6.092,lip-rear,6.295,.242)
            a.box('Cream',0,D+.159,6.204,5.803,.456,.211,.009,c=.887)
            f.box('Ivory',0,0,5.622,W+.108,d,.618,.009,c=.872)
        for s in [-1,1]:
            f.box('PaleBrick',s*(W*.25+.863),0,6.213,W*.5-1.726,d-.014,3.192,.01,c=.914)
        sill=FONT_SILLS[i]
        if i in (1,3):
            f.box('PaleBrick',0,0,6.217,3.482,d-.006,sill-6.244,c=.906)
        # The 1.28 m wall can bury the thinnest voussoirs. Bring the
        # brick and cream border forward together, leaving the grille seated.
        real_window(f,3.478,d,sill,FONT_SPRING-sill,.579,3,'PaleBrick','Chalk',9.459,
                    dense=True,border_offset=.006,joined=True)
        lower_facing_collision(b,i,D,W,R)
        # Exterior pilasters, brick bands and white sill relief.
        for s in [-1,1]:
            u=(D+W*.5)*.5*s
            dx=D-W*.5
            a.box('Blocks',u,D+.014,-.416,dx+.018,.182,1.531,.021,c=.791,chip=.789)
            for k in range(6):a.box('Limestone',u,D+.041,.967+k*1.271,dx+.041,.174,.179,.014,c=.89,offset=True)
            a.box('OldBrick',s*(D-.286),D+.063,.132,.604,.251,9.112,.017,c=.856)
            blind_arch(a,4.411*s,D+.147,1.512,1.911,3.391,'RedBrick','Battered')
            rosette(a,4.411*s,D+.198,3.392,.426,'Verde','Chalk')
            # Keep decorative arches out of the north loft and the NE
            # corner where the return roof meets the brick. Shorter twins
            # stand on the exposed wall above the western lead.
            if i==1:
                blind_arch(a,4.421*s,D+.126,6.946,1.507,1.301,'RedBrick','Dark',2,True)
            elif i==0 or (i==3 and s==-1):
                blind_arch(a,4.421*s,D+.126,6.113,1.507,1.952,'RedBrick','Dark',2,True)
        decorated_rim(a.sub(y=D),2*D+.176,8.769,1.112)
        p.mesh.flush()
    # Octagon to dome. The spandrel band narrows over the diagonal niches.
    for i in range(8):
        a=p.sub(a=i*45).sub(y=R-.126,a=180)
        bands(a,W+.059,5.779,-.068,.376,.822)
        if i%2:
            panel(a,0,-.112,6.161,W+.051,2.51,'Ivory','Giallo','Verde')
            for s in [-1,0,1]:rosette(a,s*1.416,.032,7.364,.494,'Giallo','BlueSmalt' if s else 'Porphyry')
        bands(a,W+.167,8.571,-.074,.497,1.137)
    ceiling=sq.difference(disc(6.243,n=31))
    pierced(p,'GoldVault',ceiling,9.015,9.376,.947)
    pierced(p,'Lead',ceiling,9.376,9.557,.813)
    p.ring('Giallo',0,0,9.031,6.234,.108,72,8)
    p.ring('OldBrick',0,0,9.506,6.899,.277,72,8,c=.789)
    curved_cap(p,9.093,6.224,4.574,88,22,'Lead','GoldVault',thickness=.816,seams=44)
    cross_finial(p,0,0,14.405,1.482,'Gilt',90)
    wreath(p.sub(z=13.753),1.237)
    p.slab('Proconnesian',0,0,-.016,D*2,D*2,.314,c=.839)
    q.slab('Collision',0,0,-.006,D*2,D*2,.324)
    p.drum('MarbleCut',R,0,-.361,2.558,.356,36,c=.916)
    q.drum('Collision',R,0,-.337,2.433,.339,32)
    for i in range(8):
        a=p.sub(a=i*45)
        a.floorpoly('Pavonazzetto' if i%2 else 'Proconnesian',[(-.886,2.459),(.886,2.459),(2.298,5.724),(-2.298,5.724)],.0,.121,c=.947)
        a.slab('RedMarble',0,5.771,.012,4.746,.147,.078,.011,c=.891)
        a.drum('Verde',0,4.286,-.011,.914,.024,n=40,c=.763)
        a.drum('Chalk',0,4.286,.012,.761,.016,n=36,c=.901)
        a.drum('Giallo',0,4.286,.027,.516,.009,n=36,c=.926)
        a.drum('Porphyry',0,4.286,.036,.371,.009,n=32,c=.816)
    for k,(m,r) in enumerate([('Verde',2.728),('Chalk',2.514),('Giallo',2.358),('RedMarble',2.298),('Black',2.042),('Pavonazzetto',1.883)]):
        p.drum(m,0,0,-.066,r,.071+k*.006,n=58,c=.93)
    p.instance('MarbleFont',0,0,.049,0.,limit=119.)
    p.instance('WaterInFont',0,0,.049,0.,limit=51.)
    # Keep the solid rim and its rounded ends on the same outline as the font.
    pierced(q,'Collision',outline.buffer(.004,quad_segs=2).simplify(.0015),-.066,1.413,1.)
    for s in [-1,1]:
        hang(p.sub(a=s*75),0.,3.056,13.088,3.633,'Lamp_GlassSingle',1.345,1.07)
    hang(p,0,0,13.461,4.62,'Polykandelon_Cross',.846,1.494)
    lamp(p.pt(0,0,6.721),'SkyFill',176,977,4757)
    paired(p,q)

def court_screen(t):
    """A reconstructed marble lattice behind the second row of columns."""
    # Fixed lintels and column bases bound the screen. Give each panel
    # a rectangular head, with room for the capitals on the court face.
    rear=-.327
    t.box('Cream',0,rear,.037,6.112,.206,.364,.012,c=.887)
    t.box('Proconnesian',0,rear,.357,6.226,.284,.128,.011,c=.958)
    t.box('Verde',0,rear,.381,6.239,.293,.026,.004,c=.847)
    t.box('Proconnesian',0,rear,2.306,6.171,.239,.166,.011,c=.952)
    t.box('Giallo',0,rear,2.341,6.178,.253,.041,.005)
    t.box('MarbleCut',0,rear,.447,.156,.182,1.893,.009)
    for sign in (-1,1):
        for left,right in ((1.152,1.602),(2.296,3.041)):
            x=sign*(left+right)*.5
            t.box('Proconnesian',x,rear,.452,right-left,.168,1.897,.009,c=.941)
            t.box('Verde',x,rear-.084,.509,right-left-.142,.019,1.769,.006,c=.894)
            t.box('Cream',x,rear-.095,.557,right-left-.194,.016,1.672,.005,c=.968)
        for left,right,n in ((.078,1.152,5),(1.602,2.296,4)):
            for i in range(1,n):
                x=sign*(left+(right-left)*i/n)
                t.box('MarbleCut',x,rear,.453,.051,.123,1.886,.005,c=.956)
            for i in range(1,8):
                z=.481+(2.312-.481)*i/8
                t.box('MarbleCut',sign*(left+right)*.5,rear,z-.026,
                      right-left+.042,.106,.052,.005,c=.966)


def court_vault(a):
    """Segmental barrel on two transverse stone ribs."""
    # The former circular profile cut through the capitals and the
    # screen. Spring from the back of the upper lintel, below the loft.
    soffit=a.sub(0,-1.668,0,90.)
    soffit.spandrel('Cream',0,0,5.035,1.364,15.173,6.045,n=40,rise=.732)
    soffit.arch('Giallo',0,0,5.019,1.347,15.091,.068,n=40,rise=.709)
    for side in (-1,1):
        rib=a.sub(side*3.44,-1.668,0,90.)
        rib.arch('Proconnesian',0,0,4.897,1.348,.747,.229,n=32,rise=.675)
        rib.arch('Verde',0,0,4.891,1.331,.231,.043,n=32,rise=.661)
    # Retain the suspended lamp and its chain. Carry the anchor down
    # from the crown on a turned marble and bronze fitting.
    for m,z,r,h,top in [('Proconnesian',5.651,.244,.137,.306),
                         ('Verde',5.608,.235,.057,.239),
                         ('Giallo',5.563,.166,.058,.207),
                         ('Bronze',5.451,.071,.137,.141),
                         ('Bronze',5.358,.049,.115,.081)]:
        a.drum(m,0,-1.493,z,r,h,24,top=top,b=.005)

def porches():
    x,y=-29.182,50.803
    p,q=point_pair('PorchesOfOctagon',x,y,-.009)
    # Western narthex. Three bays lead off the long walk from the square.
    a,b=inset(p,q,-10.565,0,.013,90)
    long_arcade(a,b,3,4.784,3.556,.248,3.086,'OldArcade','Lodge',None,None,
                arches=True,m=2,lamp_top=5.357)
    for i in [-1,0,1]:
        dx=4.784*i
        vault(a.sub(dx,-1.49),4.803,3.092,3.612,2.174,'Milk','Giallo',16)
        if i:
            font_seat(a,b,dx,-2.256,-.01)
            pots(a,dx-1.504*i,-1.919,.006,2,'Fern',.927,i)
    for s in [-1,1]:
        a.box('OldBrick',s*7.652,-1.455,3.588,.529,3.164,2.722,.013,c=.894)
        a.box('PaleBrick',s*7.708,-.078,-.351,.411,.791,4.362,.024,c=.857)
        b.box('Collision',s*7.708,-.078,-.351,.411,.791,3.972)
        blind_arch(a.sub(s*7.521,-1.417,0,-90*s),0,0,4.173,1.78,1.412,'RedBrick','Dark',2,True)
    # A low lead roof clears the arcade springers and the projecting
    # marble shelf of the western lights. The hanger ends inside the vault.
    a.box('Cedar',0,-1.176,6.084,15.309,3.577,.299,.014,c=.864,grain=1)
    tiled_slope(a,'Lead',0,-1.117,15.711,3.824,6.491,.129)
    a.slab('MarbleCut',0,-1.352,.004,15.436,3.708,.166,.014,c=.842)
    b.slab('Collision',0,-1.349,.004,15.436,3.712,.177)
    # North porch with a vaulted lower room and an inaccessible upper
    # storey. Hold the screen short of the two door swings.
    a,b=inset(p,q,0,-10.592,.0,180.)
    for s in [-1,1]:
        for x0 in [7.076,3.44]:
            f=a.sub(x0*s,.015)
            f.box('OldBrick',0,0,-.41,1.012,1.217,6.509,.027,c=.851)
            b.box('Collision',x0*s,0,-.39,1.061,1.272,6.43)
            # Keep the marble base and its projecting chalk belt solid
            # on all four sides. Leave the passage open above the belt.
            b.box('Collision',x0*s,.026,-.39,1.124,1.370,1.534,.015)
            b.box('Collision',x0*s,.048,1.105,1.222,1.457,.200,.012)
            f.box('MarbleCut',0,.011,-.136,1.114,1.36,1.273,.018,c=.849,chip=.87)
            for h in [1.11,2.806,4.842]:
                f.box('Chalk',0,.033,h,1.212,1.447,.19,.012,c=.88)
            for t in [-1,1]:rosette(f.sub(a=90-90*t),0,.63,2.134,.363,'RedMarble','Giallo')
        font_seat(a,b,s*5.049,-2.331,.006)
        pots(a,s*6.607,-1.844,.004,1,'Nettle',1.016,int(s*24))
    court_vault(a)
    # Two pairs of white marble colonettes. The lintel over the principal
    # opening carries the second row. Distances from the survey are estimates.
    for j in range(2):
        t=a.sub(z=j*2.569)
        for i in [-2,-1,1,2]:
            dx=(1.377 if abs(i)==1 else 2.521)*(1 if i>0 else -1)
            t.instance('OldArcade',dx,0,.015,k=.679)
            if j==0:supports(b,dx,0,.011,.169,2.463)
        t.box('Proconnesian',0,.024,2.409,6.842,.648,.199,.019,c=.911)
        t.box('Verde',0,.006,2.415,6.869,.696,.047,.007,c=.808)
        t.box('Chalk',0,.01,2.511,6.912,.761,.09,.014,c=.939)
        if j:court_screen(t)
    for s in (-1,1):
        # The two flank openings occupy the clear 2.624 m between the
        # brick piers. Keep the arch heads below the facade course.
        x=s*5.258
        a.spandrel('OldBrick',x,.021,3.693,1.325,.783,6.126,n=28,rise=1.207)
        a.arch('Proconnesian',x,.047,3.693,1.247,.852,.127,n=28,rise=1.141)
        a.voussoirs('MarbleCut',x,.51,3.693,1.279,.32,.243,21,
                    'Giallo',4,rise=1.166)
        for dx in (-1.419,1.419):
            a.box('MarbleCut',x+dx,.464,3.549,.336,.457,.157,.012)
            a.box('Giallo',x+dx,.462,3.634,.345,.472,.029,.005)
    a.slab('Proconnesian',0,-1.268,.004,15.206,4.051,.216,.017,c=.857)
    b.slab('Collision',0,-1.268,.004,15.206,4.051,.29)
    # Retain the upper facade and three triples. A single solid block
    # previously buried the back of the north windows and cut the soffit.
    # Provide a floor above the barrel vault, end walls and a pierced front.
    a.box('OldBrick',0,-1.293,5.857,15.181,3.536,.289,.013,c=.872)
    a.box('OldBrick',0,.128,5.126,15.173,.706,1.006,.011,c=.899)
    for side in (-1,1):
        # In this rotated frame the east wall is on the negative side.
        # House the hip of the adjoining porch without shifting the facade.
        thickness=.714 if side<0 else .624
        a.box('OldBrick',side*(7.59-thickness*.5),-1.589,6.112,
              thickness,2.951,3.201,.01,c=.872)
        for offset,width in ((2.29,1.132),(6.803,1.591)):
            a.box('OldBrick',side*offset,.068,6.119,width,.85,3.194,.011,c=.89)
    for i in (-1,0,1):
        # Align the two central screens on the north axis.
        width,rise=(3.182,.53) if i else (3.478,.579)
        real_window(a.sub(i*4.432,.068),width,.862,FONT_SILLS[2],FONT_SPRING-FONT_SILLS[2],
                    rise,3,'OldBrick','Proconnesian',9.313,border='RedBrick',dense=True,joined=True)
    for s in [-1,1]:
        blind_arch(a.sub(s*7.584,-1.102,0,-s*90),0,0,6.079,2.066,2.457,'OldBrick','Dark',2,True)
    bands(a,15.292,5.179,.567,.473,1.321)
    decorated_rim(a.sub(y=.487),15.423,8.696,1.091)
    a.box('Lead',0,-1.233,9.264,15.917,3.996,.206,.031,c=.861)
    hang(a,0,-1.493,5.392,3.412,'Lamp_SilverDish',.813,.952)
    paired(p,q)
def baptism_routes():
    inspection('Font',[
        stop('Outside',-42.614,60.396,-.299,15,-42,1.93),
        stop('Garden',-37.491,37.919,-.009,16,34,1.611),
        stop('Screen',-28.903,37.518,-.009,13,97,1.437),
        stop('Western',-42.642,50.794,-.009,6,0,1.491),
        stop('Door',-38.88,50.876,-.009,8,-9,1.677),
        stop('Octagon',-33.561,50.438,.012,11,5,1.448),
        stop('Kion',-32.142,49.142,.017,1,27,1.371),
        stop('Marble',-30.979,51.176,.044,-16,-14,1.492),
        stop('Steps',-27.273,51.143,.044,-19,-167,1.48),
        stop('Niche',-26.713,52.03,.017,14,66,1.312),
        stop('Ceiling',-31.013,49.99,.028,68,26,1.373),
        stop('Altar',-27.203,49.838,.031,14,14,1.332),
        stop('Porch',-29.19,48.267,.014,4,-90,1.426),
        stop('Returns',-15.757,54.843,-.012,17,187,1.364),
        stop('Lamps',-33.261,50.447,.027,9,8,3.886,True,True)])
    inspection('Through',[
        stop('Hall',-43.217,26.63,.004,8,84,2.239),
        stop('Yard',-43.115,39.143,-.003,13,50,1.427,False),
        stop('Arcade',-42.372,50.803,.0,8,0,1.26,False),
        stop('_Door',-38.692,50.814,.021,3,0,.113,False),
        stop('Room',-32.352,50.802,.022,6,3,1.712,False),
        stop('_Niche',-31.792,48.373,.016,7,10,.094,False),
        stop('Well',-29.06,48.559,.029,-11,92,1.362,False),
        stop('Basin',-26.834,48.419,.024,3,137,1.228,False),
        stop('Apse',-22.248,50.823,.005,9,-173,1.322,False),
        stop('_Centre',-26.593,50.823,.023,-4,173,.065,False),
        stop('Columns',-29.18,48.464,.017,14,-96,1.405,False),
        stop('Porch',-29.182,41.602,.005,6,-90,1.45,False),
        stop('Courtyard',-29.182,37.688,.0,12,-170,1.411,False),
        stop('Gate',-42.362,37.866,.004,10,-89,1.319,False)])
def baptism():
    baptism_room();porches();baptism_routes()
