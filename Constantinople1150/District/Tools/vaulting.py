"""Upper half of Hagia Sophia. Cut pendentives connect the four great arches
to the windowed dome. Each gallery light is an aperture in a masonry body.
Dome height above floor ~55.5 m. The exact 1150 profile is uncertain.
"""
from transept import *
def dome_point(r,a,z):
    return circle(0,0,r,a,z)
def strip(p,mat,low,high,n,a=0,span=360,inward=False,c=.952,ripple=.0,mode='sphere',dx=0.,tilt=0.):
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
            if mode=='gold':
                # A polar projection equalises tile spacing at the crown.
                fall=1.+.173*(r/14.)**2
                uv.append((x*fall/u,y*fall/v))
            else:uv.append((k*step*max(rl,rh)/u,-(dx+(length if z==zh else 0.))/v))
        p.face(mat,pos,c,uv,ns)
def curved_cap(p,z,r,h,n,rows,outer='Lead',lining='GoldVault',a=0.,span=360.,thickness=.73,seams=0,ribs=0,centre_radius=0.):
    inner=[];outside=[]
    for j in range(rows+1):
        f=j*pi/(2*rows)
        inner.append((z+h*sin(f),max(.013,r*cos(f))))
        outside.append((z+(h+thickness)*sin(f),max(.017,(r+thickness)*cos(f))))
    for j in range(rows):
        strip(p,outer,outside[j],outside[j+1],n,a,span,c=.837+.043*(j%3))
        strip(p,lining,inner[j],inner[j+1],n,a,span,True,c=.953-.023*(j%2),dx=0,mode='gold')
        if j%3==1:
            height,rr=outside[j]
            p.ring('Lead',0,0,height,rr+.006,.027,n,5,a=a,span=span,c=.731)
    for k in range(seams+(1 if span<359 and seams else 0)):
        t=radians(a+span*k/seams)
        for j in range(rows):
            (h1,r1),(h2,r2)=outside[j:j+2]
            p.rod('Lead',dome_point(r1+.017,t,h1+.023),dome_point(r2+.017,t,h2+.023),.044,n=6,c=.839)
    for k in range(ribs+(1 if span<359 and ribs else 0)):
        t=radians(a+span*k/ribs)
        for j in range(rows):
            (h1,r1),(h2,r2)=inner[j:j+2]
            if r2<centre_radius:break
            for side,m in [(-1,'BlueSmalt'),(0,'GoldVault'),(1,'RedSmalt')]:
                def pt(h,r,q):return dome_point(r-.083,t+(side*.137+q*.079)/max(r,1.),h-.096)
                p.face(m,[pt(h1,r1,-1),pt(h2,r2,-1),pt(h2,r2,1),pt(h1,r1,1)])
    zi,ri=inner[-1]
    p.drum(lining,0,0,zi-.013,.09,.091,12)
    p.drum(outer,0,0,zi+thickness-.04,.128,.09,12)
def great_arch(p,r,depth,step=0.):
    """Opening under the dome, central section. Local +Y points away from
    the nave. The narrow crown band ties into the pendentive surface.
    """
    p.arch('GoldVault',0,0,SPRING,r,depth,1.668,n=62)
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

def seraph(p):
    """Symbolic six-wing mosaic on a spherical surface, stylised conjecture.
    Vertical coordinate follows the meridian. A compact ribbon vocabulary
    keeps the feathers readable at the intended 30 to 45 metre distance.
    """
    L=RADIUS*sqrt(2.)
    def uv(u,v,layer=.0):
        h=(v+10.602)/L
        rho=(L-.069-layer)*cos(h)
        return circle(0,0,rho,pi*.25+u/L,SPRING+(L-.069-layer)*sin(h))
    def inlay(m,pts,layer=.0):
        # Correctly orient the entire laid mosaic towards the nave.
        pts=[uv(x,y,layer) for x,y in pts]
        if dot(cross(minus(pts[1],pts[0]),minus(pts[2],pts[0])),minus((0,0,SPRING),pts[0]))<0:pts.reverse()
        p.face(m,pts)
    def disc(m,x,y,r,h,delta,n=23):
        for i in range(n):
            a=i*tau/n;b=(i+1)*tau/n
            inlay(m,[(x,y),(x+r*cos(a),y+h*sin(a)),(x+r*cos(b),y+h*sin(b))],delta)
    def band(m,a,b,w,f,g,z):
        x,y=a;u,v=b
        nx,ny=unit((y-v,u-x))
        inlay(m,[(x-w*f*nx,y-w*f*ny),(x+w*f*nx,y+w*f*ny),(u+w*g*nx,v+w*g*ny),(u-w*g*nx,v-w*g*ny)],z)
    for j,(heading,reach,width) in enumerate([(9,4.93,1.213),(55,4.729,1.254),(-75,4.566,1.007)]):
        for sign in [-1,1]:
            theta=radians(heading)
            along=np.array([sign*cos(theta),sin(theta)])
            normal=np.array([-sign*sin(theta),cos(theta)])
            def turn(x,y):return along*x+normal*y
            for k in range(12):
                off=(k-5.5)/5.5
                length=reach*(1.-.232*off**2+.028*(k%2))
                end=turn(length,width*off)
                mid=turn(length*.603,width*off*.81+.214*sin(pi*k/11))
                start=turn(.567,width*off*.14)
                m=['BlueSmalt','GreenSmalt','RedSmalt'][j]
                depth=.039*j+.004*k
                for s,b,thick in [(0,m,.206),(1,'Giallo',.112),(2,'Pavonazzetto' if k%2 else 'Chalk',.063)]:
                    band(b,start,mid,thick,.162,1.,depth+s*.029)
                    band(b,mid,end,thick,1.,.127,depth+s*.029)
                disc('BlueSmalt',mid[0],mid[1],.108,.105,depth+.11,9)
    for j,(m,r) in enumerate([('BlueSmalt',1.189),('RedSmalt',1.076),('Smalt',.984),('Giallo',.886),('Black',.735)]):
        disc(m,0.,.164,r,r,.249+j*.079,28)
    # At scale a face in six tones, with contrasting mandorla and hair.
    disc('Umber',0,.041,.527,.685,.652)
    disc('Giallo',0,.032,.463,.608,.723)
    for side in (-1,1):
        disc('BlueSmalt',side*.205,.124,.131,.048,.771,12)
        disc('Chalk',side*.21,.109,.081,.028,.809,9)
        disc('Black',side*.19,.113,.032,.048,.838,9)
        band('Black',(.087*side,.236),(.319*side,.281),.039,.54,1.03,.824)
    band('Umber',(0,.23),(-.056,-.174),.034,.319,1.18,.818)
    disc('RedSmalt',0.,-.286,.147,.04,.835,11)
def pendentives():
    p=Frame(Piece('DomeTransitions'))
    r=RADIUS
    for k in range(4):
        a=p.sub(a=k*90)
        B=r+.642
        great_arch(a.sub(0,B),r-.051,1.481)
        # Cut a sphere with the four planes of the nave. The edges coincide
        # with the semicircles of the great arches at every section.
        n=32;l=35
        def course(f,j,offset=0):
            h=r*f;rr=sqrt(2*r*r-h*h)
            lo=acos(min(1.,r/rr));angle=mix(lo,pi*.5-lo,j/l)
            return circle(0,0,rr+offset,angle,SPRING+h)
        for i in range(n):
            lo=i/n;hi=(i+1)/n
            # Distribute vertical rings more densely near the final cornice.
            lo=sin(lo*pi*.5);hi=sin(hi*pi*.5)
            for j in range(l):
                args=[(lo,j),(hi,j),(hi,j+1),(lo,j+1)]
                if i==0:args.pop(-1)
                pts=[course(u,v) for u,v in args]
                mat='BlueSmalt' if j in (1,l-2) else 'GoldVault'
                ns=[unit(minus((0,0,SPRING),v)) for v in pts]
                tuv=[((v[1]-v[0])*.83,-v[2]) for v in pts]
                a.face(mat,pts,normalscale(1.,i,j),uv=tuv,normal=ns)
                a.face('PaleBrick',[course(u,v,.739) for u,v in args][::-1],.816)
        seraph(a)
    # Circular seat and lighting walkway.
    for j,(z,r0,t,r1,m) in enumerate([(39.118,15.706,.132,15.472,'BlueSmalt'),(39.233,15.502,.201,15.41,'Smalt'),(39.411,15.441,.229,15.271,'Chalk'),(39.635,15.269,.341,15.202,'Giallo'),(39.949,15.257,.174,15.16,'Black'),(40.107,15.174,.197,15.067,'Chalk'),(40.281,15.081,.557,15.537,'Proconnesian')]):
        p.lathe(m,0,0,z,[(0,18.338),(t,18.338),(t,r1),(0,r0),(0,18.338)],128,caps=False)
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
            a.arch('BlueSmalt',0,-.68,base+height,w*.5-.099,.169,.23,n=23)
            a.arch('Smalt',0,-.669,base+height,w*.5+.143,.147,.123,n=21)
            a.box('Proconnesian',0,-.596,base-.159,step+.012,.58,.183,.015)
        return n*step*.5
    # A full band of niches below the main register.
    p.box('GoldVault',0,0,22.921,23.013,1.419,3.826)
    p.box('OldBrick',0,.624,23.036,23.123,.398,3.665,c=.812)
    for i in range(7):
        x=(i-3)*3.208
        b=p.sub(x,-.731,0,180)
        blind_arch(b,0,0,23.786,1.811,2.52,'Giallo','BlueSmalt',1,False)
        rosette(b,0,.192,25.15,.621,'GoldVault','RedSmalt',8)
    bands(p.sub(0,-.671,0,180),23.016,26.411,.126,.33,.943)
    r1=row(7,3.207,2.122,26.704,2.946,False,31.491)
    r2=row(5,3.977,2.423,31.443,4.821,True,38.844)
    for side in [-1,1]:
        p.box('OldBrick',side*(r2+11.299)*.5,0,31.461,11.299-r2+.029,1.27,7.501)
        p.box('GoldVault',side*(r2+11.299)*.5,-.641,31.461,11.299-r2+.033,.073,7.483)
        p.box('GoldVault',side*13.824,-.221,23.459,5.377,1.417,15.396)
        p.box('PaleBrick',side*11.379,.235,23.311,.52,1.314,15.528)
        for j in range(4):p.box('Limestone',side*12.109,.549,25.911+j*3.309,2.272,.398,.249,.017)
    p.box('GoldVault',0,0,38.666,29.551,1.322,1.784)
    p.box('PaleBrick',0,.735,38.731,28.994,.21,1.796)
    p.arch('RedBrick',0,1.17,25.431,11.124,1.838,1.984,n=52,rise=12.576)
    shell.ringwork(p,0,2.163,25.431,11.118,12.588,.431,.619,'OldBrick')
    shell.ringwork(p,0,2.121,25.431,11.87,13.327,.324,.717,'RedBrick')
    p.arch('Limestone',0,2.219,25.431,12.796,.471,.139,n=51,rise=14.271)
    p.arch('Lead',0,.666,25.431,12.882,3.859,.197,n=52,rise=14.36)
    for z in [31.21,23.286]:
        bands(p,22.663,z,.51,.57,1.073)
        bands(p.sub(a=180),22.651,z,.539,.871,.876)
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
    for j in range(n):
        theta=(j+.5)*360/n
        a=p.sub(a=theta).sub(y=mid)
        a.box('PaleBrick',0,0,base-.027,wide+.018,depth,.446)
        a.box('Proconnesian',0,-depth*.5,base+.223,wide-.201,.317,.182,.016,c=.844)
        for sign in [-1,1]:
            a.box('PaleBrick',sign*(wide+w)*.25,0,base+.401,(wide-w)*.5+.043,depth,z-base-.392)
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
        p.lathe(m,0,0,base+delta,[(0,16.061),(0,mag),(height,mag),(height,16.024)],n*2,caps=False)
    # Main shell loft. At the window heads the inner surface transitions into
    # a low hemispherical cap. Ribs die away into the central image roundel.
    curved_cap(p,z,inner,DOME_Z-z,160,31,'Lead','GoldVault',a=0,thickness=.979,seams=80,ribs=40,centre_radius=5.631)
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
    for k in range(5):
        r=6.238-.186*k
        height=z+(DOME_Z-z)*sqrt(max(0.,1-r*r/(inner*inner)))
        p.ring(['BlueSmalt','RedSmalt','GoldVault','GreenSmalt','Smalt'][k],0,0,height-.109,r,.128,104,8)
    # Iconography above the dome is uncertain. Sample the period Christ
    # medallion from the surviving lunette as a documented artistic analogy.
    def top(r,t):
        return circle(0,0,r,t,z+(DOME_Z-z)*sqrt(max(0.,1-r*r/(inner*inner)))-.157)
    def tex(r,t):
        return (.487+.113*r*sin(t)/5.487,.246+.14*r*cos(t)/5.487)
    for j in range(88):
        a,b=tau*j/88,tau*(j+1)/88
        for k in range(12):
            l=5.578*k/12;h=5.578*(k+1)/12
            args=[(l,a),(l,b),(h,b),(h,a)]
            if k==0:args=args[1:]
            p.face('Panel_RoyalLunette',[top(*i) for i in args],uv=[tex(*i) for i in args])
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
    for k in (-1,0,1):
        # Local positive Y is outwards along the radius of the side conch.
        a=cap.sub(a=-90+60*k)
        d=14.404 if k else 13.958
        rise=sqrt(R*R-d*d)
        cut=acos(d/R)
        # At angle t the sectional radius to the arch at y=d is d/cos(t).
        def sample(t,v,outer=False):
            f=acos(min(1.,d/(R*cos(t))))
            u=f+(pi*.5-f)*v
            q=R+(1.255 if outer else 0)
            pos=(q*cos(u)*sin(t),q*cos(u)*cos(t),Z+q*sin(u))
            return pos,unit(minus((0,0,Z),pos))
        N=36; M=32
        for i in range(N):
            lo=mix(-pi/6.,pi/6.,i/N)
            hi=mix(-pi/6.,pi/6.,(i+1)/N)
            for j in range(M):
                for out in (False,True):
                    args=[(lo,j/M),(hi,j/M),(hi,(j+1)/M),(lo,(j+1)/M)]
                    if j==M-1:args.pop(-1)
                    if out:args.reverse()
                    pts,ns=zip(*(sample(t,v,out) for t,v in args))
                    material='Lead' if out else 'GoldVault'
                    if not out and j==0 and abs(hi)<cut:material='BlueSmalt'
                    uv=[(pt[0]*1.087,(pt[2]*.746-pt[1]*.731)*1.098) for pt in pts]
                    a.face(material,pts,.932,uv=uv,normal=[times(n,-1) for n in ns] if out else list(ns))
            if i%4==0:
                for j in range(M):
                    pt0,_=sample(lo,j/M,True);pt1,_=sample(lo,(j+1)/M,True)
                    a.rod('Lead',pt0,pt1,.067,n=6,c=.799)
        # A broad band at the join between main half dome and axial barrel.
        depth=3.046 if k else 8.429
        cy=d+depth*.5-.178
        a.arch('GoldVault',0,cy,Z,rise-.074,depth,1.224,n=41)
        a.arch('PaleBrick',0,cy,Z,rise+1.028,depth+.071,.263,n=41)
        a.arch('Lead',0,cy,Z,rise+1.242,depth+.154,.196,n=41)
        for s in [-1,1]:
            edge=cy+s*(depth*.5-.099)
            a.arch('BlueSmalt',0,edge,Z,rise-.156,.593,.36,n=39)
            a.arch('RedSmalt',0,edge+.316,Z,rise-.144,.14,.294,n=39)
            a.arch('Smalt',0,edge-.316,Z,rise-.138,.124,.289,n=39)
        if k:
            # Upper circular conch of the porphyry exedra. Open through
            # to the great half-dome and visible above the lower roof.
            conch=a.sub(0,d+2.501)
            conch.arch('Lead',0,.03,Z,rise+1.308,.667,.156,n=37)
            curved_cap(conch,Z,rise+.039,rise-.063,32,14,'Lead','GoldVault',0.,180.,1.121,20,6,1.14)
            for side in [-1,1]:
                a.box('RedBrick',side*(rise+.566),cy,22.741,1.573,3.847,1.217,.034,c=.864)
                a.box('Lead',side*(rise+.836),cy,23.96,1.403,4.06,.185,.024)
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
                a.box('GoldVault',side*(rise+.659),cy,22.531,1.601,depth+.118,1.899)
                a.box('OldBrick',side*(rise+1.212),cy,23.247,.808,depth+.267,1.412)
                a.box('Lead',side*(rise+1.224),cy,24.55,.867,depth+.321,.157,.016)
                bands(a.sub(side*(rise+.601),cy,0,90),depth,22.544,0,1.927,1.412)
        # The intersections of adjacent circular sections sit on wedge piers.
        rad=R+.48
        for s in [-1,1]:
            f=a.sub(a=s*30)
            f.box('GoldVault',0,rad,21.928,2.135,2.344,2.25)
            f.box('PaleBrick',0,rad+.571,23.651,1.617,1.824,3.644,.054,c=.897)
            f.box('Limestone',0,rad+.571,27.097,1.734,1.987,.358,.033,c=.881)
            f.box('Lead',0,rad+.571,27.354,1.982,2.147,.224,.028,c=.822)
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
        for s in [-1,1]:q.instance('GalleryPlain',x,.498*s,13.815)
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
    for j in [-1,1]:
        a=p.sub(j*7.6,0)
        a.box('RedBrick',0,0,23.207,.942,1.696,8.358,.017,c=.924)
        a.box('Lead',0,0,31.447,1.071,1.944,.214,.031)
    p.mesh.save()
def east_apse():
    p,q=point_pair('Sanctuary',38.019,0,0,-90)
    # Three principal faces. Two short returns meet the wall and the
    # marble bench follows the circle. The stagger is visible on pl. 19.
    R=7.276
    shell.bema_end(p,q,R,skirt,revet,bands)
    # The dome over the eastern sanctuary continues the axial barrel.
    curved_cap(p,23.651,R,7.391,44,21,'Lead','GoldVault',0.,180.,1.17,26,0)
    for j in range(3):
        p.arch(['BlueSmalt','RedSmalt','GoldVault'][j],0,-.329+j*.138,23.654,R-.261,.144,.307,n=46,rise=7.032)
    # Projected inlay follows the underside of the shell. UVs go from the
    # footstool to the halo, retaining the tessellated image's orientation.
    def patch(s,t):
        theta=.036+t*1.224
        phi=(.5-s)*.863/(cos(theta)**.799)
        u,v=sin(phi),cos(phi)
        return ((R-.231)*cos(theta)*u,(R-.231)*cos(theta)*v,23.65+7.16*sin(theta))
    for j in range(32):
        for k in range(35):
            args=[(j/32,k/35),(j/32,(k+1)/35),((j+1)/32,(k+1)/35),((j+1)/32,k/35)]
            pts=[patch(*a) for a in args]
            uv=[(s,1-t) for s,t in args]
            if dot(cross(minus(pts[1],pts[0]),minus(pts[2],pts[0])),minus((0,0,23.653),pts[0]))<0:pts.reverse();uv.reverse()
            p.face('Panel_Apse',pts,uv=uv)
    # Floor across the curved end and high seating of the clergy.
    p.drum('MarbleCut',0,0,-.32,7.541,.315,48,c=.92)
    q.drum('Collision',0,0,-.479,7.447,.48,48)
    p.box('Proconnesian',0,0,-.229,14.844,1.221,.234,.018,c=.88,offset=True)
    q.slab('Collision',0,0,.009,14.903,1.215,.258)
    for j in range(5):
        radius=6.62-j*.408;ht=1.057-j*.204
        p.lathe('Proconnesian',0,0,0,[(.002,radius),(ht,radius),(ht,radius-.392),(0,radius-.392)],42,caps=False,a=0,span=180.)
        p.ring('RedMarble',0,0,ht-.083,radius-.385,.047,38,6,a=0,span=180.)
        q.lathe('Collision',0,0,0,[(-.162,radius+.06),(ht,radius+.06),(ht,radius-.412),(-.146,radius-.412)],28,caps=False,a=0,span=180.)
    for s in [-1,1]:
        p.box('RedBrick',s*7.601,0,-.337,1.263,1.627,24.837)
        p.box('GoldVault',s*7.091,.139,5.06,.473,1.404,19.328)
        q.box('Collision',s*7.58,0,-.411,1.295,1.671,13.091)
    lamp(p.pt(0.,2.067,10.97),'SkyFill',167,1481,5230)
    lamp(p.pt(0.,-1.62,24.873),'SkyFill',289,1550,5060)
    paired(p,q)

def upper_church():
    global glass
    finish('HighGlass',0x758996,.579,glow=[.104,.144,.207],sunGlass=True)
    glass=Piece('Lattices',cast=False,df=False,nanite=False)
    pendentives();high_lights()
    glass=Piece('DrumLattices',cast=False,df=False,nanite=False)
    great_dome();glass.save()
    semidome(0);semidome(180);west_lunette();east_apse()
    dome_views()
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
