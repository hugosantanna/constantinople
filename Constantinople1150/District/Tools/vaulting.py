"""Upper half of Hagia Sophia. Cut pendentives connect the four great arches
to the windowed dome. Each gallery light is an aperture in a masonry body.
Dome height above floor ~55.5 m. The exact 1150 profile is uncertain.
"""
from transept import *
import mosaic
from vaultlights import glasses
import vault_lead
import apse
def dome_point(r,a,z):
    return circle(0,0,r,a,z)
def strip(p,mat,low,high,n,a=0,span=360,inward=False,c=.952,ripple=.0,mode='sphere',dx=0.,tilt=0.,chart=None):
    """Loft two rings given by height and radius. Decimal angles in degrees,
    order and normals automatically changed for linings. U runs round the drum,
    V follows section length. Rib displacement gives a fine ribbed lead cap.
    """
    zl,rl=low;zh,rh=high
    step=radians(span)/n;start=radians(a)
    u,v=matfactors(mat)
    length=hypot(zh-zl,rh-rl)
    for j in range(n):
        args=[(zl,rl,j),(zl,rl,j+1),(zh,rh,j+1),(zh,rh,j)]
        if inward:args.reverse()
        pos=[];ns=[];uv=[]
        for z,r,k in args:
            t=start+step*k
            wave=ripple*sin(20*t)**2
            x,y,z1=circle(0,0,r+wave,t,z)
            pos.append((x+dx,y,z1+tilt*wave))
            ns.append(times(unit(((zh-zl)*cos(t),(zh-zl)*sin(t),rl-rh)),-1 if inward else 1))
            if chart is not None:
                uv.append(chart(x,y,z1))
            elif mode=='gold':
                # A polar projection equalises tile spacing at the crown.
                fall=1.+.173*(r/14.)**2
                uv.append((x*fall/u,y*fall/v))
            else:uv.append((k*step*max(rl,rh)/u,-(dx+(length if z==zh else 0.))/v))
        p.face(mat,pos,c,uv,ns)
def curved_cap(p,z,r,h,n,rows,outer='Lead',lining='GoldVault',a=0.,span=360.,thickness=.73,seams=0,ribs=0,centre_radius=0.,art=None):
    inner=[];outside=[]
    for j in range(rows+1):
        f=j*pi/(2*rows)
        inner.append((z+h*sin(f),max(.013,r*cos(f))))
        outside.append((z+(h+thickness)*sin(f),max(.017,(r+thickness)*cos(f))))
    sheet=outer==vault_lead.SHEET
    chart=vault_lead.chart(z,r+thickness,h+thickness) if sheet else None
    for j in range(rows):
        strip(p,outer,outside[j],outside[j+1],n,a,span,c=.877 if sheet else .837+.043*(j%3),chart=chart)
        if not art:strip(p,lining,inner[j],inner[j+1],n,a,span,True,c=.953-.023*(j%2),dx=0,mode='gold')
        if j%3==1:
            height,rr=outside[j]
            p.ring(outer if sheet else 'Lead',0,0,height,rr+.006,.027,n,5,a=a,span=span,c=.731)
    for k in range(seams+(1 if span<359 and seams else 0)):
        t=radians(a+span*k/seams)
        for j in range(rows):
            (h1,r1),(h2,r2)=outside[j:j+2]
            p.rod(outer if sheet else 'Lead',dome_point(r1+.017,t,h1+.023),dome_point(r2+.017,t,h2+.023),.044,n=6,c=.839)
    for k in range(ribs+(1 if span<359 and ribs else 0)):
        t=radians(a+span*k/ribs)
        for j in range(rows):
            (h1,r1),(h2,r2)=inner[j:j+2]
            if r2<centre_radius:break
            for side,m in [(-1,'BlueSmalt'),(0,'GoldVault'),(1,'RedSmalt')]:
                def pt(h,r,q):return dome_point(r-.083,t+(side*.137+q*.079)/max(r,1.),h-.096)
                p.face(m,[pt(h1,r1,-1),pt(h2,r2,-1),pt(h2,r2,1),pt(h1,r1,1)])
    zi,ri=inner[-1]
    if art:mosaic.cap(p,art,z,r,h,n,rows,a,span)
    else:p.drum(lining,0,0,zi-.013,.09,.091,12)
    p.drum(outer,0,0,zi+thickness-.04,.128,.09,12)
def great_arch(p,r,depth,step=0.):
    """Opening under the dome, central section. Local +Y points away from
    the nave. The narrow crown band ties into the pendentive surface.
    """
    # Restrict gold to the intrados. The exposed outer ring is brick.
    p.arch('GoldVault',0,0,SPRING,r,depth,.407,n=62)
    p.arch('PaleBrick',0,0,SPRING,r+.402,depth+.008,1.266,n=62)
    for side in [-1,1]:
        b=p.sub(0,side*depth*.5,0,0 if side==1 else 180)
        b.arch('BlueSmalt',0,.032,SPRING,r-.059,.118,.179,n=63)
        b.arch('RedSmalt',0,.062,SPRING,r+.114,.147,.059,n=63)
        b.arch('GoldVault',0,.039,SPRING,r+.162,.092,.238,n=63)
        b.arch('Giallo',0,.03,SPRING,r+.369,.09,.046,n=63)
        p.arch('BlueSmalt',0,side*(depth*.5-.228),SPRING,r-.087,.146,.128,n=61)
        p.arch('RedSmalt',0,side*(depth*.5-.416),SPRING,r-.064,.1,.096,n=61)
    p.arch('RedSmalt',0,0,SPRING,r-.075,.593,.118,n=61)
    p.arch('BlueSmalt',0,0,SPRING,r-.11,.451,.152,n=61)
    for j in range(76):
        t=(j+.5)*pi/76
        x=(r-.107)*cos(t);z=SPRING+(r-.107)*sin(t)
        p.round('Smalt',x,0,z-.093,.123,.22,n=8)

def pendentives():
    """Each face is the spherical triangle between two great arches.
    The six-winged figure is conjectural. Colour the actual glass, including
    the halo. There are no feathers, roundels or backboards in front of it.
    """
    p=Frame(Piece('DomeTransitions'))
    r=RADIUS
    L=r*sqrt(2.)
    mat=mosaic.register('Hexapterygon')
    mosaic.inject(mat+'_C',mosaic.ART/'Original'/'Hexapterygon.png')
    hu,hv=matfactors(mat)
    def course(t,j):
        # Distances along the meridian and the parallel through this row.
        rho=L*cos(t/L)
        width=pi*.25-acos(min(1.,r/rho))
        phi=(2.*j-1.)*width
        angle=pi*.25+phi
        x,y,z=circle(0,0,rho,angle,SPRING+L*sin(t/L))
        normal=unit((-x,-y,SPRING-z))
        u=.5+rho*phi/7.648
        v=(16.55-t)/8.038
        edge=r-max(x,y)
        fringe=mosaic.ramp(edge-.257,.269)
        # Fit the six outer contours of this design. The open space above
        # and between the two upper pairs is plain gold from the surrounding
        # vault. Distance is measured across the artwork in its local frame.
        lateral=abs(u-.5)
        def reach(t,points):
            for (a,b),(c,d) in zip(points,points[1:]):
                if t<=a:return b
                if t<c:return mix(b,d,(t-a)/(c-a))
            return points[-1][1]
        # Divide the side wings from the rising inner pair with a smooth
        # valley. No horizontal art boundary runs across the gold.
        crest=reach(lateral,[(0.,.011),(.039,.061),(.076,.087),(.124,.123),
                       (.173,.201),(.201,.213),(.256,.167),(.38,.099),
                       (.427,.069),(.457,.024),(.479,.056),(.5,.1)])
        breadth=reach(v,[(.014,.453),(.072,.48),(.14,.49),(.241,.482),(.304,.453),
                         (.358,.418),(.423,.369),(.48,.307),(.522,.246),
                         (.596,.239),(.66,.216),(.716,.17),(.816,.094),
                         (.877,.054),(.929,.036),(.992,.002)])
        upper=mosaic.ramp(v-crest+.034,.037)
        taper=mosaic.ramp(breadth-lateral+.051,.054)
        amount=fringe*taper*upper*mosaic.ramp(.5-lateral,.013)*mosaic.ramp(min(v,1.-v),.01)
        return ((x,y,z),normal,(rho*phi/hu,-t/hv),mosaic.uv(u,v),shade(.961,alpha=amount))
    rings=([i*8.38/22 for i in range(22)]+mosaic.axis(8.38,16.63,.072)+
           # A final hidden course reaches 12 cm into the circular seat.
           # Avoid a needle triangle at the exact spherical tangent.
           [16.63+(L*pi*.25-.162-16.63)*i/10 for i in range(1,11)])
    # Straight sides of the arch cut are shared all the way around.
    # Sample radially so that a strip of glass is always available to
    # blend at the tips without a square outline.
    steps=132
    rows=[[course(t,i/steps) for i in range(steps+1)] for t in rings]
    for k in range(4):
        a=p.sub(a=k*90)
        great_arch(a.sub(0,r+.642),r-.051,1.481)
        for i,(low,high) in enumerate(zip(rows,rows[1:])):
            for j in range(steps):
                corners=[low[j],high[j],high[j+1]]
                if i:corners.append(low[j+1])
                mosaic.quad(a,mat,corners)
        # The outer brick skin has its own lighter subdivision.
        prev=[]
        for t in rings[::3]+([rings[-1]] if (len(rings)-1)%3 else []):
            outer=[]
            for j in range(37):
                (x,y,z),n,*_=course(t,j/36)
                outer.append((x-.739*n[0],y-.739*n[1],z-.739*n[2]))
            if prev:
                for j in range(36):
                    pts=[outer[j+1],outer[j],prev[j]]
                    if prev[0]!=prev[-1]:pts.insert(0,prev[j+1])
                    a.face('PaleBrick',pts,.816)
            prev=outer
    # Circular seat and lighting walkway.
    for j,(z,r0,t,r1,m) in enumerate([(39.118,15.706,.132,15.472,'BlueSmalt'),(39.233,15.502,.201,15.41,'Smalt'),(39.411,15.441,.229,15.271,'Chalk'),(39.635,15.269,.341,15.202,'Giallo'),(39.949,15.257,.174,15.16,'Black'),(40.107,15.174,.197,15.067,'Chalk'),(40.281,15.081,.557,15.537,'Proconnesian')]):
        # The mosaic stops in the mass of the drum. Carry the marble
        # courses through above the limestone in the exterior saddle.
        back=17.602 if j<2 else 18.338
        p.lathe(m,0,0,z,[(0,back),(t,back),(t,r1),(0,r0),(0,back)],128,caps=False)
    p.lathe('Limestone',0,0,39.116,[(0,17.541),(0,18.312),(.025,18.338),
             (.309,18.338),(.309,17.541),(0,17.541)],128,caps=False,smooth=False)
    for j in range(104):
        a=p.sub(a=360*j/104)
        a.box('Proconnesian',0,15.233,39.641,.234,.244,.291,.034,c=.89)
    p.mesh.save()
def normalscale(v,i,j):
    return v*(.965+.013*cos(.83*i+.78*j))
def light_screen(p,w,depth,base,h,rise,amount=1.):
    # A single-sided light diffuser just behind the interior transenna.
    # Solar irradiance is provided by the scene's atmospheric light. The
    # glazing is outside the solid wall mesh, and does not block the sun.
    g=p.sub(0,.339-depth*.5,base,mesh=glass)
    r=w*.5
    rim=[(-r,0.),(r,0.)]+[(r*cos(t*pi/24),h+rise*sin(t*pi/24)) for t in range(25)]
    middle=(0,0,h*.48)
    rim=[(x,0,z) for x,z in rim]
    for j,t in enumerate(rim):
        g.face('HighGlass',[middle,rim[j-1],t],c=[shade(amount),shade(amount*.59),shade(amount*.59)])
def high_lights():
    """Two north/south tympana with seven lower and five upper openings.
    The narrow outer load arches are separate from the great inner order.
    """
    p=Frame(Piece('LightWall'))
    def row(n,step,w,lo,h,higher,top):
        for j in range(n):
            x=(j-.5*(n-1))*step
            a=p.sub(x,0)
            height=h if not higher else h-(abs(j-(n-1)/2)**1.94)*.688
            base=lo
            real_window(a,w,1.273,base,height,w*.5,1,'OldBrick','Chalk',top,border='RedBrick',near=True)
            light_screen(a,w,1.273,base,height,w*.5,.765)
            u=(step+w)*.25
            for s in [-1,1]:
                x0=u*s
                a.box('OldBrick',x0,0,base,(step-w)*.5+.081,1.277,top-base+.04)
                a.box('GoldVault',x0,-.639,base,(step-w)*.5+.07,.072,top-base+.026,c=.953)
                if j in (0,n-1,3):shell.fabric(a.sub(x0),(step-w)*.5,.643,base+.292,top-.517,round(x0*5)+j,.451)
            a.spandrel('GoldVault',0,-.642,base+height,w*.5,.109,top-.013)
            # Project the smalt below the chalk impost at the spring.
            a.arch('BlueSmalt',0,-.68,base+height-.011,w*.5-.099,.169,.23,n=23,rise=w*.5-.088)
            a.arch('Smalt',0,-.669,base+height,w*.5+.143,.147,.123,n=21)
            a.box('Proconnesian',0,-.596,base-.159,step+.012,.58,.183,.015)
        return n*step*.5
    # A full band of niches below the main register.
    mosaic.tympana()
    # Cover the external cut edge of the bishops' gold field (26.747 m)
    # all the way up to the stone sill of the lower bank of windows.
    p.box('OldBrick',0,.624,23.036,23.123,.398,3.728,c=.812)
    bands(p.sub(0,-.671,0,180),23.016,26.411,.126,.33,.943)
    # Keep the seven axes above the bishops. Bring the shoulders of
    # the shorter upper rank inside the curve of the exterior load arch.
    row(7,3.207,2.122,26.786,2.864,False,31.491)
    r2=row(5,3.534,2.423,31.443,4.821,True,38.844)
    for side in [-1,1]:
        p.box('OldBrick',side*(r2+11.299)*.5,0,31.461,11.299-r2+.029,1.27,7.501)
        p.box('GoldVault',side*(r2+11.299)*.5,-.641,31.461,11.299-r2+.033,.073,7.483)
        # Return the wall in brick outside the arch. Keep the nave gold
        # inside its circular opening, including the lower springing.
        p.box('PaleBrick',side*13.824,-.216,23.459,5.377,1.407,15.396)
        arc=[(side*x,SPRING+sqrt(max(0.,RADIUS**2-x*x)))
             for x in (RADIUS*cos(i*acos(11.1355/RADIUS)/36) for i in range(37))]
        p.profile('GoldVault',[(side*11.1355,23.459),(side*RADIUS,23.459)]+arc,-.912,.035)
        # Wrap the edge of the gold skin onto the exposed brick return.
        # Follow the same arch, seating the trim behind both facings.
        edge=[(side*x,SPRING+sqrt(RADIUS**2-x*x)) for x in (11.1295,11.1675)]
        p.profile('GoldVault',[(x,23.451) for x,h in edge]+edge[::-1],-.762,.326)
        p.box('PaleBrick',side*11.379,.235,23.311,.52,1.314,15.528)
        for j in range(4):p.box('Limestone',side*12.109,.549,25.911+j*3.309,2.272,.398,.249,.017)
    p.box('PaleBrick',0,0,38.666,29.551,1.322,1.784)
    p.box('GoldVault',0,-.652,38.666,10.414,.031,1.784)
    # Close the two exposed shoulders above the load arch. Cut the lower
    # edge to the extrados so the interior window heads remain clear.
    outer=RADIUS+1.55
    for side in (-1,1):
        shoulder=[(side*x,SPRING+sqrt(outer**2-x*x))
                  for x in (4.5+.25*i for i in range(35))]
        p.profile('PaleBrick',shoulder+[(side*13.,40.641),(side*4.5,40.641)],-.734,.202)
    p.box('PaleBrick',0,.735,38.731,28.994,.21,1.796)
    # Keep the extrados and lead coping. The intrados clears the outer
    # jambs and the springing of every window, on both sides of the nave.
    p.arch('RedBrick',0,1.17,25.431,11.654,1.838,1.454,n=52,rise=13.021)
    shell.ringwork(p,0,2.163,25.431,11.648,13.033,.431,.476,'OldBrick')
    shell.ringwork(p,0,2.121,25.431,12.217,13.597,.324,.512,'RedBrick')
    p.arch('Limestone',0,2.219,25.431,12.796,.471,.139,n=51,rise=14.271)
    p.arch('Lead',0,1.608,25.431,12.882,2.018,.197,n=52,rise=14.36)
    # The exterior molding does not set the height of the ledge below
    # the bishops. Recess only the lower nave projection to y=16.750.
    for z in (30.979,23.286):bands(p,22.663,z,.51,.57,1.073)
    bands(p.sub(a=180),22.651,30.979,.539,.871,.876)
    bands(p.sub(a=180),22.651,23.075,.514,.389,.876)
    # The structural arch sits outside the gold-lined load arch.
    # Close the shoulders right up to the circular cornice.
    p.box('PaleBrick',0,0,40.401,22.448,1.323,.597)
    p.box('Lead',0,0,40.764,22.666,1.541,.199,.022)
    p.mesh.save(False)
    place('LightWall',(0,17.557,0.),0)
    place('LightWall',(0,-17.557,0.),180)
    glass.save(False)
    place(glass.name,(0,17.557,0.),0)
    place(glass.name,(0,-17.557,0.),180)
def drum_return(p,z,inner,n,face,seat):
    # The wall below is a forty-sided prism. Fit the lower edge to
    # those planes and the upper edge to the 160 vertices of the cap.
    # A circular lip over a flat wall leaves crescent-shaped soffits.
    pitch=tau/n
    for j in range(n):
        mid=(j+.5)*pitch
        axis=int(abs(cos(mid))>abs(sin(mid)))
        def sample(k,h):
            a=(j+k/4)*pitch
            start=face/cos(a-mid)
            blend=h*h*(3.-2.*h)
            r=mix(start,inner,blend)
            slope=6.*h*(1.-h)*(inner-start)/(z-seat)
            # Analytic inward normal to the eased transition. It is
            # horizontal at each end and follows the flat wall below.
            skew=(1.-blend)*start*tan(a-mid)/r
            normal=unit((-cos(a)-skew*sin(a),-sin(a)+skew*cos(a),slope))
            return circle(0,0,r,a,mix(seat,z,h)),normal
        for i in range(6):
            for k in range(4):
                pts,ns=zip(sample(k,(i+1)/6),sample(k+1,(i+1)/6),
                           sample(k+1,i/6),sample(k,i/6))
                # Carry the plane of the wall's tile chart up to the cap.
                p.face('GoldVault',pts,normal=ns,detail=[(q[axis],-q[2]) for q in pts])
    # A solid backing behind the joint, entirely outside both linings.
    p.lathe('GoldVault',0,0,z,[(-.344,inner+.007),(-.344,inner+.223),
            (.182,inner+.223),(.182,inner+.007),(-.344,inner+.007)],
            4*n,caps=False,smooth=False)

def great_dome():
    p=Frame(Piece('GreatDome'))
    base=CORNICE;z=44.831
    inner=16.037;depth=2.181
    # Forty actual openings with arched transennae, inside and out.
    n=40
    pitch=tau/n
    mid=inner+.5*depth
    wide=2*(inner+depth+.032)*tan(.5*pitch)
    w=1.43
    seat=z-.320
    face=inner-.062
    half=face*tan(.5*pitch)
    for j in range(n):
        theta=(j+.5)*360/n
        a=p.sub(a=theta).sub(y=mid)
        # Rebate the drum infill behind the brick arch return.
        a.box('PaleBrick',0,0,base-.027,wide+.018,depth-.024,.446)
        a.box('Proconnesian',0,-depth*.5,base+.223,wide-.201,.317,.182,.016,c=.844)
        for sign in [-1,1]:
            a.box('PaleBrick',sign*(wide+w)*.25,0,base+.401,(wide-w)*.5+.043,depth-.024,z-base-.392)
        # Cut both shoulders and the head from one planar lining behind
        # the ribs, preserving the jamb and arch clearances of the transenna.
        sill=base+.385
        spring=base+2.892
        head=[(-.752*cos(i*pi/17),spring+.752*sin(i*pi/17)) for i in range(18)]
        outline=[(-half,sill),(-.7065,sill),(-.7065,spring)]+head+[
            (.7065,spring),(.7065,sill),(half,sill),(half,seat),(-half,seat)]
        a.profile('GoldVault',outline,face-mid+.043,.086)
        a.box('GoldVault',wide*.451,-.5*depth,base+.381,.655,.284,z-base-.216)
        a.box('BlueSmalt',wide*.451,-.5*depth-.123,base+.377,.156,.171,z-base-.242)
        real_window(a,w,depth,base+.389,2.496,w*.5,1,'OldBrick','Proconnesian',z+.071,border='PaleBrick',near=True)
        light_screen(a,w,depth,base+.389,2.496,w*.5,.941+.056*sin(j*pi/20))
        a.arch('GoldVault',0,-depth*.501,base+2.892,.742,.269,.254,n=17)
        a.box('RedBrick',wide*.5,depth*.5+.326,base-.273,.969,1.803,3.884,.013,c=.922)
        a.box('Limestone',wide*.5,depth*.5+.361,base+1.348,1.062,1.889,.221,.017,c=.861)
        a.box('Lead',wide*.5,depth*.5+.361,base+3.526,1.169,1.975,.219,.046)
        if j%5==0:a.box('MarbleCut',wide*.5,depth*.5+.449,base+2.606,.996,1.894,.227,.018)
        if j%8==0:p.mesh.flush()
    for m,delta,mag,height in [('Limestone',-.618,18.758,.383),('Lead',-.217,18.963,.132),('Lead',3.885,18.572,.187)]:
        # The upper sheet must end outside the crown lining, even at the
        # shortest chord of this 80-sided curb.
        lip=inner+.069 if delta>3. else 16.024
        p.lathe(m,0,0,base+delta,[(0,16.061),(0,mag),(height,mag),(height,lip)],n*2,caps=False)
    drum_return(p,z,inner,n,face,seat)
    # Main shell loft. At the window heads the inner surface transitions into
    # a low hemispherical cap. Ribs die away into the central image roundel.
    curved_cap(p,z,inner,DOME_Z-z,160,31,vault_lead.SHEET,'GoldVault',a=0,thickness=.979,seams=80,ribs=40,centre_radius=5.631,art='Crown')
    for j in range(40):
        theta=j*pi/20
        for k in range(18):
            t1=k*pi/(2*24);t2=(k+1)*pi/(2*24)
            for s in [-1,1]:
                pts=[circle(0,0,inner*cos(t),theta+s*.011,z+(DOME_Z-z)*sin(t)-.138) for t in (t1,t2)]
                p.rod('GoldVault',pts[0],pts[1],.116*(1.-k*.022),n=6,c=.889)
        # Radial lead ridge fades at the dome's crown.
        a=p.sub(a=9*j)
        a.beam('Lead',(0,18.684,base+3.704),(0,16.683,z+1.099),.536,.233,c=.773)
    p.drum('Lead',0,0,DOME_Z+.831,1.736,.227,n=36,b=.06)
    p.drum('Bronze',0,0,DOME_Z+.991,.554,.692,n=22,top=.318)
    p.round('Gilt',0,0,DOME_Z+1.539,.423,.811,n=22)
    cross_finial(p,0,0,DOME_Z+2.229,4.322,'Gilt',90)
    p.mesh.save()

def semidome(angle):
    """Half sphere, cut by three intersecting cylinders. The trim edges
    match the chords through which the two exedras and axial vault enter."""
    cap=Frame(Piece('Axial'+str(angle)),16.672*cos(radians(angle)),0,0,angle)
    R=15.762;Z=SPRING
    glasses(cap.sub(a=-90),glass,'Axial',R,R,Z,1.255)
    for k in (-1,0,1):
        # Local positive Y is outwards along the radius of the side conch.
        a=cap.sub(a=-90+60*k)
        d=14.404 if k else 13.958
        rise=sqrt(R*R-d*d)

        # A broad band at the join between main half dome and axial barrel.
        east=(angle==0 and not k)
        depth=3.046 if k else apse.X-16.672-d+.178 if east else 8.429
        cy=d+depth*.5-.178
        if east:mosaic.angel(a,cy,Z,rise-.074,depth,1.224)
        elif not k:
            # Close the west barrel behind the lunette. Turn the last
            # course to brick before its cut end reaches the weather face.
            # Carry the return through the full thickness of the grille.
            turn=.985
            a.arch('GoldVault',0,cy-.5*turn,Z,rise-.074,depth-turn,1.224,n=41)
            a.arch('OldBrick',0,cy+.5*(depth-turn),Z,rise-.074,turn,1.224,n=41)
        else:a.arch('GoldVault',0,cy,Z,rise-.074,depth,1.224,n=41)
        a.arch('PaleBrick',0,cy,Z,rise+1.028,depth+.071,.263,n=41)
        a.arch('Lead',0,cy,Z,rise+1.242,depth+.154,.196,n=41)
        for s in [-1,1]:
            if not k and s==1:continue
            edge=cy+s*(depth*.5-.099)
            # Return the central stripe below the edging and the edging
            # below the barrel so no two colours share a cut face.
            shell.arch_trim(a,'BlueSmalt',0,edge,Z,rise-.156,.593,.36,39,.010)
            shell.arch_trim(a,'RedSmalt',0,edge+.316,Z,rise-.144,.14,.294,39,.005)
            shell.arch_trim(a,'Smalt',0,edge-.316,Z,rise-.138,.124,.289,39,.005)
        if k:
            # Upper circular conch of the porphyry exedra. Open through
            # to the great half-dome and visible above the lower roof.
            conch=a.sub(0,d+2.501)
            conch.arch('Lead',0,.03,Z,rise+1.308,.667,.156,n=37)
            glasses(conch,glass,'Corner',rise+.039,rise-.063,Z,1.121)
            for side in [-1,1]:
                a.box('GoldVault',side*(rise+.579),cy,22.721,1.198,3.074,.945)
            conch.drum('Lead',0,0,Z+rise+.911,.639,.231,n=18)
            conch.lathe('GoldVault',0,0,22.74,[(0,rise+1.14),(.992,rise+1.14),(.992,rise-.1),(0,rise-.1),(0,rise+1.14)],32,caps=False,a=0,span=180)
            for m,ht,rr in [('Chalk',23.212,.168),('BlueSmalt',23.415,.091),('Smalt',23.521,.058)]:
                conch.ring(m,0,0,ht,rise-.116,rr,37,7,a=0,span=180.)
        for i in range(11):
            y=cy+(i-5)*depth/11.
            a.arch('Lead',0,y,Z,rise+1.404,.076,.061,n=33,c=.769)
        if k==0:
            # The far opening to the altar and the high west lunette are
            # slightly wider than those of the four corner chambers.
            for side in [-1,1]:
                a.box('GoldVault',side*(rise+.571),cy,22.623,1.234,depth+.068,1.032)
                a.box('OldBrick',side*(rise+1.191),cy,23.578,.569,depth+.083,.972)
                a.box('Lead',side*(rise+1.215),cy,24.526,.671,depth+.139,.157,.016)
        # Close the wedge between the two cut circles once, above the
        # continuous course of marble. No rectangular plug down the nave.
        if k:
            f=cap.sub(a=-90+30*k)
            f.floorpoly('GoldVault',[(-.287,15.64),(.287,15.64),(.972,17.488),(-.972,17.488)],23.707,1.041)
            f.floorpoly('Lead',[(-.184,16.184),(.184,16.184),(.734,17.379),(-.734,17.379)],24.662,1.041)
        cap.mesh.flush()
    # Concentric bands at the high, flat part of the semi-dome.
    for j,r in enumerate([2.3,2.57,2.78]):
        h=Z+sqrt(R*R-r*r)
        cap.ring(['RedSmalt','BlueSmalt','Smalt'][j],0,0,h-.123,r,.112,49,7,a=-90,span=180.)
    cap.mesh.save()
def west_lunette():
    p=Frame(Piece('WestWindow'),-38.142,0,0,90)
    # Gallery over the royal doors. Three arches on paired columns as shown
    # in the longitudinal section. Finishes are reconstructed.
    q=p.sub(a=180)
    r=7.255
    gaps=[-r,-2.643,2.643,r]
    for i,(a,b) in enumerate(zip(gaps,gaps[1:])):
        w=b-a;x=.5*(a+b)
        t=q.sub(x,0)
        strip0=w*.5-.301
        t.spandrel('GoldVault',0,0,19.852,strip0,1.51,23.721,rise=strip0)
        t.arch('Pavonazzetto',0,.823,19.852,strip0-.051,.267,.299,n=21)
        t.arch('BlueSmalt',0,.971,19.852,strip0+.217,.12,.139,n=21)
        for s in (-1,1):t.box('GoldVault',s*(w*.5-.141),0,19.679,.382,1.511,4.117)
        gallery_fence(t,w)
        skirt(t.sub(y=.746),w)
    for x in gaps[1:-1]:
        for s in [-1,1]:q.instance('GalleryPlain',x,.554*s,13.815)
    bands(q,14.923,22.776,.693,1.129,1.283)
    p.box('PaleBrick',0,0,23.243,15.57,1.588,1.112)
    p.box('Lead',0,.866,23.98,15.913,.497,.202,.034)
    # One continuous arc, crossed by many parallel marble bars.
    r=7.227;z=24.303;rise=6.484
    p.spandrel('PaleBrick',0,0,z,r,1.623,31.358,n=42,rise=rise)
    p.arch('OldBrick',0,.799,z,r,.737,.638,n=44,rise=rise)
    p.arch('BlueSmalt',0,-.794,z,r,.247,.431,n=39,rise=rise)
    p.voussoirs('PaleBrick',0,1.147,z,r-.039,.221,.713,39,'Limestone',6,rise=rise-.034)
    p.arch('Lead',0,.464,z,r+.673,1.917,.168,n=42,rise=rise+.679)
    p.arch('Proconnesian',0,0,z,r-.114,.353,.171,n=40,rise=rise-.104)
    shell.lattice_head(p.sub(z=z),r-.101,rise-.097,3,'Chalk',.17)
    for s in [-1,1]:
        x=s*(r-.101)/3.
        h=rise*sqrt(1.-(x/r)**2)
        p.box('Proconnesian',x,0,z-.114,.677,.644,.446,.026)
        p.drum('Chalk',x,0,z+.247,.334,.271,n=23,top=.227,b=.016)
        p.drum('Proconnesian',x,0,z+.474,.221,h-.943,n=24,top=.191)
        p.ring('MarbleCut',x,0,z+h-.524,.207,.033,n=22)
        p.drum('Chalk',x,0,z+h-.478,.205,.326,n=22,top=.313,b=.011)
        p.box('Proconnesian',x,0,z+h-.182,.713,.712,.275,.018)
    p.box('MarbleCut',0,0,z+2.987,12.816,.416,.213,.015,c=.929)
    p.box('MarbleCut',0,0,z+.816,14.41,.463,.187,.018,c=.896)
    for j in range(9):
        x=(j-4)*1.591
        p.box('Proconnesian',x,0,z-.416,1.58,.269,1.27,.023,c=.942,offset=True)
        shell.carved_cross(p.sub(x,-.139,z+.312,180),0,0,0,.403)
    # Cover the broad shoulders behind the arch. The sheet tucks
    # beneath the raised lead caps on both of the jambs.
    p.box('Lead',0,0,31.323,14.391,1.827,.152,.019,c=.831)
    for j in [-1,1]:
        a=p.sub(j*7.6,0)
        a.box('RedBrick',0,0,23.207,.942,1.696,8.358,.017,c=.924)
        a.box('Lead',0,0,31.447,1.071,1.944,.214,.031)
    p.mesh.save()
def apse_cornice(p):
    # The circular courses turn into the reveal. Across the face of each
    # jamb they step up to the straight bands of the bema piers. Mitre
    # the risers in the same order as the stone, black fillet and coping.
    scale=1.103
    for m,z,h,ri,edge,offset,thickness,projection in [
            ('GoldVault',22.232,.214,6.175,.404,0.,0.,0.),
            ('Limestone',22.409,.149,6.099,.508,0.,.130,.036),
            ('Black',22.538,.081,6.022,.548,.124,.056,.077),
            ('MarbleCut',22.61,.115,5.973,.586,.173,.093,.173),
            ('Proconnesian',22.711,.161,5.896,.635,.251,.146,.225),
            ('GoldVault',22.86,.247,6.182,.385,0.,0.,0.)]:
        ro=7.336
        p.lathe(m,0,0,z,[(0.,ro),(h,ro),(h,ri+.031),(h-.019,ri),(.018,ri),(0.,ri+.032),(0.,ro)],
                96,caps=False,smooth=False,a=0.,span=180.)
        if m=='GoldVault':
            turn=[(7.214,z),(7.214,z+h)]
        else:
            # Match bands() on the 4.127 m piers at |Y| = 9.321 m.
            # Splay the last joint into the bevel of the straight slab.
            join=9.321-4.127*.5-.074-(.684+scale*projection)*.5
            b=22.673+offset*scale
            top=b+thickness*scale
            step=6.753-offset*scale
            nose=step-thickness*scale
            turn=[(step,z),(step,b),(join-.012,b),(join+.027,b+.003),
                  (join+.027,top-.003),(join-.012,top),(nose,top),(nose,z+h)]
        lip=[(ri+.031,z+h),(ri,z+h-.019),(ri,z+.018),(ri+.032,z)]
        for s in (-1,1):
            # Meet the step against its gold bed instead of running the
            # raised coping through the top of the lower return.
            back=.382 if m=='Proconnesian' else 0.
            if back:
                block=[*lip,(6.324,z),(6.324,z+h)]
                p.profile(m,[(s*u,level) for u,level in block],-.5*back,back)
            p.profile(m,[(s*u,level) for u,level in lip+turn],-.5*(edge+back),edge-back)
    # Retain the lower impost. Seat it on a sloping corbel and carry
    # the upper stone down to it instead of leaving an isolated shelf.
    for s in (-1,1):
        a=p.sub(s*6.655,0.,0.,-90*s)
        a.profile('Giallo',[(s*v,h) for v,h in [
            (.094,21.737),(.312,21.737),(.389,21.834),(.446,22.069),
            (.446,22.118),(.094,22.118)]],0.,1.094)
        p.box('MarbleCut',s*6.655,-.253,22.019,1.127,.398,.098,.013)
        p.box('Giallo',s*6.664,-.244,22.378,1.107,.481,.338,.017)

def east_apse():
    p,q=point_pair('Sanctuary',apse.X,0,0,-90)
    # Three principal faces. Two short returns meet the wall and the
    # marble bench follows the circle. The stagger is visible on pl. 19.
    R=apse.R
    shell.bema_end(p,q,R,skirt,revet,bands)
    # The dome over the eastern sanctuary continues the axial barrel.
    glasses(p,glass,'Apse',R,apse.H,apse.BASE,apse.SKIN)
    # One semicircular cornice in front of the five wall facets. The
    # polygonal exterior has its own masonry and flashing.
    # The stepped lip and garland sit below the original sloping sills.
    apse_cornice(p)
    from archscript import rim
    rim(p)
    # Floor across the curved end and high seating of the clergy.
    p.drum('MarbleCut',0,0,-.32,6.615,.315,48,c=.92)
    q.drum('Collision',0,0,-.479,6.515,.48,48)
    p.box('Proconnesian',0,0,-.229,14.844,1.221,.234,.018,c=.88,offset=True)
    q.slab('Collision',0,0,.009,14.903,1.215,.258)
    for j in range(5):
        radius=6.128-j*.346;ht=1.057-j*.204
        p.lathe('Proconnesian',0,0,0,[(.002,radius),(ht,radius),(ht,radius-.334),(0,radius-.334)],42,caps=False,a=0,span=180.)
        p.ring('RedMarble',0,0,ht-.083,radius-.329,.047,38,6,a=0,span=180.)
        q.lathe('Collision',0,0,0,[(-.162,radius+.06),(ht,radius+.06),(ht,radius-.351),(-.146,radius-.351)],28,caps=False,a=0,span=180.)
    for s in [-1,1]:
        p.box('RedBrick',s*7.21,.327,-.337,1.981,1.261,23.378)
        p.box('GoldVault',s*6.527,.246,5.06,.703,1.093,18.035)
        # Keep the patterned impost in sequence with the floor slabs.
        bands(p.sub(s*6.652,-.207),1.139,22.098,0,.389,1.046)
        # The apse narrows inside the two broader bema returns.
        p.box('GoldVault',s*6.701,-.286,5.046,1.117,.102,18.031,.012)
        p.box('MarbleCut',s*6.687,-.288,.052,1.117,.105,5.01,.017)
        q.box('Collision',s*7.003,.246,-.411,1.679,1.149,13.091)
    lamp(p.pt(0.,2.067,10.97),'SkyFill',167,1481,5230)
    lamp(p.pt(0.,-1.62,24.873),'SkyFill',289,1550,5060)
    paired(p,q)

def upper_church():
    global glass
    vault_lead.register()
    vault_lead.review()
    finish('HighGlass',0x758996,.579,glow=[.104,.144,.207],sunGlass=True)
    glass=Piece('Lattices',cast=False,df=False,nanite=False)
    pendentives();high_lights()
    glass=Piece('DrumLattices',cast=False,df=False,nanite=False)
    great_dome();glass.save()
    glass=Piece('ConchLights',cast=False,df=False,nanite=False)
    semidome(0);semidome(180);west_lunette();east_apse()
    glass.save()
    dome_views()
    sightlines()
def sightlines():
    # Exercise mouse wheel, limits, controller cycle, release and re-entry
    # through the same camera interpolation used while walking.
    angles=[82.,38.,27.,20.,14.,10.,10.,14.,10.,38.,82.,38.]
    inspection('StudyLens',[stop('Step%02d'%k,17.15,.083,.164,49.13,-.21,1.12)+[a] for k,a in enumerate(angles)])
    inspection('Virgin',[
        stop('Doors',-33.246,.056,0,22,0,2.284),
        stop('FromDoors',-33.246,.056,0,20.3,0,1.456)+[20.],
        stop('West',-21.663,1.233,0,23.8,-1.12,1.451)+[32.],
        stop('Crossing',-.394,4.632,0,33.68,-6.47,1.673)+[31.],
        stop('Near',12.331,5.76,0,38.623,-11.,1.771)+[31.],
        stop('Mother',12.331,5.76,0,42.2,-11.,1.829)+[19.],
        stop('Axis',17.15,.083,.164,48.92,-.24,1.615)+[37.],
        stop('Gabriel',17.84,3.074,0,55.57,12.25,1.664)+[28.],
        stop('Foot',25.993,.027,.156,61.31,-.143,1.844)+[22.],
        stop('Windows',37.237,.091,.156,81.5,-1.,1.59)+[38.],
        stop('Candle',12.331,5.76,0,41.8,-11.,2.049,True,True)+[29.],
        stop('Rest',-33.246,.056,0,22,0,2.05,True,True)])

def dome_views():
    inspection('Dome',[
        stop('Doors',-33.246,.056,0,22,0,2.171),
        stop('FromWest',-26.216,-4.538,0,42,12,1.483),
        stop('FromEast',21.916,2.777,0,36,185,1.344),
        stop('TowardsEast',-.394,0,0,29,0,1.633),
        stop('Crown',.146,.213,0,86,0,1.519),
        stop('Pendentive',11.622,10.961,0,69,27,1.468),
        stop('Conch',8.611,-7.814,0,43,35,1.314),
        stop('Apse',21.523,-2.116,0,32,5,1.548),
        stop('Under',35.482,.144,.156,73,0,1.46),
        stop('West',9.731,-4.014,0,16,176,1.394),
        stop('Night',-21.086,-2.509,0,18,6,3.439,True,True),
        stop('Gold',-11.591,3.76,0,61,5,1.954,True,True),
        stop('Court',-89.866,7.672,0,18,-6,3.363),
        stop('Square',-61.616,133.478,-.319,14,-61,1.624)])
