"""Hagia Sophia, outer precinct in 1150.
Plan proportions after Lethaby & Swainson, figs. 3, 5 and 24. The former
cloister, fountains, rooflines and paving are interpretations, not surveys.
"""
from forum import *
from finishes import clone,procedural,noise,norm,maps,writeimage,cv2
# West wall, narthex screen, outer face, sides of the former atrium.
WEST,SCREEN,FACE=-38.35,-48.19,-55.68
ROWX,ENDX,PITCH=-94.555,-56.635,3.16
COURT_Y,WALL_Y=24.5,31.27
AXIS=-61.375
WESTWALL=ROWX-6.77
GATE2=-42.375
def mosaic_gold():
    """Each tessera has a different reflective slope and glass/foil colour."""
    if not (TEXTURES/'Smalt_M.png').exists():
        n=1024;count=64
        rng=np.random.default_rng(689)
        y,x=np.mgrid[:n,:n].astype('f')
        x+=.78*noise(n,32,rng)+.92*noise(n,4,rng)
        y+=.65*noise(n,32,rng)+1.61*noise(n,8,rng)
        d=n/count
        i,j=np.floor(x/d).astype(int)%count,np.floor(y/d).astype(int)%count
        f,g=(x%d)-d*.5,(y%d)-d*.5
        def localnoise():return rng.standard_normal((count,count)).astype('f')[j,i]
        ax,ay=localnoise(),localnoise()
        edge=np.minimum(8-np.abs(f),8-np.abs(g))
        mask=np.clip(.94*edge-.36+.125*localnoise(),0,1)
        h=mask*(.88+.17*localnoise()+.027*(ax*f+ay*g))+.01*noise(n,256,rng)
        value=.91+.08*localnoise()+.04*noise(n,4,rng)+.043*noise(n,256,rng)
        color=np.stack([248.*value,190.*value+10.*localnoise(),77.*value+19.*localnoise()],axis=2)
        color=np.maximum(0,color*mask[:,:,None]+[101.,64.,36.]*(1-mask[:,:,None]))
        rough=.28+.046*localnoise()+.38*(1-mask)
        spec=.732+.07*localnoise()
        writeimage(TEXTURES/'Smalt_C.png',color)
        writeimage(TEXTURES/'Smalt_N.png',norm(h,2.53))
        writeimage(TEXTURES/'Smalt_M.png',255*np.stack([.68+.32*mask,rough,spec*mask],axis=2))
    maps('Smalt',1.,1.,(.874,.874))
    clone('BlueSmalt','Smalt',[.061,.184,1.45],metal=.26)
    clone('GoldVault','Smalt',[1.,.86,.83],rough=1.28,metal=.51)
    clone('RedSmalt','Smalt',[.629,.066,.033],metal=.28)
    clone('GreenSmalt','Smalt',[.054,.339,.713],metal=.32)
    procedural('Liquid',512,0x5a8985,'ceramic',(.669,.669),.135,.36,.163,6)
    finish('Jet',0xbcd3d4,.076,.27,both=True,thin=True,opacity=.427)
def vault(p,w,d,z,rise,stone='Milk',trim='Giallo',n=15,groins=True):
    """Groined vault at centre 0,0. Groin lines run from the four corners to
    the high point. Skin faces down. Oriented groups preserve inward normals.
    """
    for i in range(4):
        # Boundary faces outward along local +Y. Vary X from -half to half.
        a=p.sub(a=i*90)
        h=w*.5 if i%2==0 else d*.5
        b=d*.5 if i%2==0 else w*.5
        # For a groin vault the edge at Y=b has a full arch, height depends on X.
        # Each quadrant bounded by the corner diagonals has |Y/b| >= |X/h|.
        for s in [-1,1]:
            def corner(t,edge,delta=0):
                x=sin(t)
                return (s*h*x,b if edge else b*x,z+rise*cos(t)+delta)
            def uv(t,edge):return (s*t*h/matfactors(stone)[0],(b if edge else b*sin(t))/matfactors(stone)[1])
            for j in range(n):
                t0,t1=j*pi*.5/n,(j+1)*pi*.5/n
                args=[(t0,False),(t0,True),(t1,True),(t1,False)]
                if j==n-1:args.pop()
                if s<0:args.reverse()
                normals=[unit((-s*rise*sin(t),0,-h*cos(t))) for t,_ in args]
                a.face(stone,[corner(t,e) for t,e in args],c=.97,uv=[uv(t,e) for t,e in args],normal=normals)
                if groins and s==1:
                    # One fine diagonal inlaid rib per corner.
                    a.rod(trim,corner(t0,False,-.019),corner(t1,False,-.019),.048,n=6)
def rosette(p,x,y,z,r,accent='Gilt',back='Verde',n=8,normal=True):
    """Inlaid floral boss on a vertical wall facing +Y."""
    q=p.sub(x,y,z,k=r)
    for i,(m,rad) in enumerate([('Proconnesian',1.044),('Gilt',1.),(back,.944),('Giallo',.811),(back,.748)]):
        q.rod(m,(0,.019*i,0),(0,.019*i+.055,0),rad,n=32)
    for i in range(n):
        t=i*tau/n
        shape=[(dist*cos(t)-x*sin(t),dist*sin(t)+x*cos(t)) for x,dist in [(0,.097),(.086,.29),(.145,.51),(.07,.634),(0,.687),(-.07,.634),(-.145,.51),(-.086,.29)]]
        q.profile(accent,shape,.146,.044,c=.893+.081*(i%2))
    q.rod('Porphyry',(0,.123,0),(0,.208,0),.146,n=16)
    q.rod('Giallo',(0,.195,0),(0,.218,0),.084,n=16)
def bands(p,w,z,y=0,d=.434,scale=1.):
    for m,step,dz,b in [('Limestone',.036,0,.13),('Black',.077,.124,.056),('MarbleCut',.173,.173,.093),('Proconnesian',.225,.251,.146)]:
        p.box(m,0,y,z+dz*scale,w+.014,d+scale*step,b*scale,.012*scale,c=.88,offset=True)
def panel(p,x,y,z,w,h,stone='Pavonazzetto',trim='RedMarble',center='Proconnesian'):
    # Spaced veneer boards, inset coloured border and two opposing grain cuts.
    a=p.sub(x,y,z)
    a.box(stone,0,0,0,w-.014,.083,h-.089,.009,c=.911,offset=True)
    a.box(trim,0,.041,.108,w-.263,.038,h-.307,.009,c=.92)
    a.box('Giallo',0,.059,.154,w-.343,.035,h-.392,.01,c=.94)
    a.box(center,0,.078,.216,w-.466,.023,h-.513,.007,c=.98,offset=True)
    for s in [-1,1]:
        a.box('Giallo',s*(w*.5-.071),.037,.049,.044,.054,h-.202,.006,c=.88)
def arcade_bay(key,w,gap):
    """Reusable bay of a vaulted cloister. Front at Y=0. Wall to the rear."""
    p=Frame(Piece(key));q=p.sub(mesh=Piece(key+'Wall','Proxy'))
    h=6.362;d=WALL_Y-COURT_Y
    r=w*.5
    p.spandrel('OldBrick',0,0,h,r,.898,8.849)
    for sign in [-1,1]:
        s=p.sub(a=180 if sign<0 else 0)
        s.arch('Cream',0,.459,h,r-.034,.134,.369)
        s.voussoirs('Proconnesian',0,.537,h,r-.051,.166,.344,19,'Giallo',3,gap=.009)
        s.arch('RedMarble',0,.552,h,r+.283,.159,.074,n=20)
        bands(s,w,8.442,.394,.281,.916)
    p.rod('Bronze',(-r,0,h-.127),(r,0,h-.127),.023,n=10)
    p.box('Limestone',0,-d*.5,8.505,w+.012,d+.76,.464,.014)
    p.box('Lead',0,-d*.5,8.944,w+.043,d+1.327,.114,.029,c=.92)
    for j in [-1,0,1]:
        p.box('Lead',j*w/3,-d*.5,9.038,.033,d+1.341,.074,.01,c=.77)
    # Barrel lining down each side. Cross-arches mark the bay divisions.
    vault(p.sub(0,-.5*d),w,d,h,2.114,'Ivory','Proconnesian',11)
    a=p.sub(-r,-.5*d,0,90)
    a.spandrel('Milk',0,0,h,d*.5,.354,8.637,n=24,rise=1.892)
    a.arch('Proconnesian',0,0,h,d*.5,.465,.136,n=24,rise=1.794)
    if gap:
        p.spandrel('RedBrick',0,-d,3.936,w*.5,.85,8.998)
        for side in [-1,1]:
            x=side*(w*.5-.085)
            p.box('MarbleCut',x,-d,-.21,.367,1.218,4.208,.037,chip=.68)
            q.box('Collision',x,-d,-.21,.38,1.197,4.232)
            p.box('Verde',x,-d,3.741,.427,1.332,.186,.013)
            p.box('Chalk',x,-d,3.923,.504,1.387,.11,.009)
            b=p.sub(0,-d,0,0 if side==1 else 180)
            b.voussoirs('RedBrick',0,.501,4.022,r-.12,.265,.386,19,'Cream',4,gap=.012)
            b.arch('MarbleCut',0,.539,4.022,r+.216,.24,.114,n=22)
            rosette(b,0,.431,6.983,.62)
        p.slab('MarbleCut',0,-d,.042,w,1.487,.16,.022,c=.82,chip=.67)
    else:
        p.box('PaleBrick',0,-d,-.217,w+.005,.85,9.216,c=.91)
        q.box('Collision',0,-d,-.278,w,.91,9.276)
        p.box('Proconnesian',0,-d+.477,-.086,w,.192,.693,.024,chip=.68)
        bands(p,w,.543,-d+.443,.27,.598)
        panel(p,0,-d+.457,.79,w-.137,3.2,'Giallo','Verde','Proconnesian')
        bands(p,w,3.899,-d+.475,.21,.66)
        panel(p,0,-d+.457,4.169,w-.162,1.931,'Chalk','Pavonazzetto','RedMarble')
        bands(p,w,6.098,-d+.491,.24,.655)
        a=p.sub(0,-d-.402,0,180)
        for j in range(6):
            a.box('Limestone',0,0,.319+1.336*j,w+.006,.141,.22,.012,c=.87,offset=True)
        a.box('Blocks',0,.024,-.135,w,.229,.795,.03,chip=.81)
        a.box('OldBrick',-w*.5,.015,.612,.369,.382,7.938,.017,c=.81)
        if key=='CourtBay':blind_arch(a,0,.03,2.248,1.407,3.199,'OldBrick','Battered')
    p.mesh.save(False);q.mesh.save(False)
def seat():
    p=Frame(Piece('BenchMarble'))
    for s in [-1,1]:
        a=p.sub(.805*s,0,0,90)
        a.box('Limestone',0,0,-.024,.591,.344,.115,.029,chip=.96)
        a.profile('MarbleCut',[(-.219,.066),(.232,.066),(.261,.327),(.183,.419),(-.217,.418),(-.269,.264)],0,.211)
        for t in [-1,1]:
            a.rod('MarbleCut',(t*.211,-.13,.328),(t*.211,.129,.328),.087,n=12)
            a.rod('Verde',(t*.211,-.142,.328),(t*.211,.147,.328),.061,n=12)
    p.box('MarbleCut',0,0,.389,2.155,.638,.131,.026,c=.97,chip=.94,offset=True)
    p.mesh.save(False)
def atrium_walks():
    seat()
    for key,w in [('CourtBay',PITCH),('CourtWest',COURT_Y*2/15)]:
        for gap in (False,True):arcade_bay(key+('Door' if gap else ''),w,gap)
    for i in range(3):
        south=i==1
        a=Frame(Piece('Atrium'+str(i)))
        b=a.sub(mesh=Piece('Atrium'+str(i)+'_Walk','Proxy'))
        if i<2:
            row=a.sub((ROWX+ENDX)*.5,COURT_Y*(1 if south else -1),0,180 if south else 0)
            n=12;w=PITCH;openings=(1,9) if south else (2,10);key='CourtBay'
        else:
            row=a.sub(ROWX,0,0,-90)
            n=15;w=COURT_Y*2/n;openings=(7,);key='CourtWest'
        for j in range(n):
            u=(j+.5-n*.5)*w
            suffix='Door' if j in openings else ''
            row.instance(key+suffix,u,0)
            row.instance(key+suffix+'Wall',u,0)
            if j%5==0 and j not in openings:
                row.instance('BenchMarble',u,-5.64,0,limit=74.)
                a1=b.sub(*row.pt(u,-5.64,0),row.a)
                a1.box('Collision',0,0,-.132,2.11,.588,.65)
            if j%4==2:
                row.rod('Iron',(u,-1.64,3.991),(u,-1.64,8.779),.016,n=6)
                row.instance('SpindleLamp',u,-1.64,3.478,k=1.56,limit=63.)
                lamp(row.pt(u,-1.64,3.817),'Oil',74,537,2270)
        for j in range(n+1):
            if i==2 and j in (0,n):continue
            u=(j-n*.5)*w
            if j%3==0:
                # Two marble shafts to each square brick pier. The plinth,
                # bonding courses and projecting impost are reconstructed.
                row.box('OldBrick',u,0,.651,1.216,1.301,5.439,.016,c=.913,offset=True)
                row.box('Limestone',u,0,-.011,1.317,1.432,.519,.029,chip=.6)
                row.box('MarbleCut',u,0,.469,1.286,1.391,.229,.017)
                for z in (.691, 2.715, 4.719, 5.951):
                    row.box('PaleBrick',u,0,z,1.229,1.317,.096,.006,c=.96,offset=True)
                row.box('Proconnesian',u,0,5.981,1.262,1.351,.108,.012,c=.89,offset=True)
                row.box('Giallo',u,0,6.08,1.298,1.411,.122,.011)
                row.box('MarbleCut',u,0,6.193,1.377,1.513,.223,.016)
                b.box('Collision',*row.pt(u,0,-.129),1.226,1.265,7.062)
            else:
                row.instance('CourtVeins' if (i+j)%4==0 else 'CourtLight',u,0)
                supports(b,*row.pt(u,0,0),.354,6.39)
        a.mesh.save();b.mesh.save()
    # Return chambers bridge the three independent walks.
    a=Frame(Piece('AtriumCorner'));b=a.sub(mesh=Piece('AtriumCornerColl','Proxy'))
    for side in [-1,1]:
        y=side*(COURT_Y+WALL_Y)*.5
        for x,height in [(ROWX-3.385,9.16),(ENDX+.52,8.96)]:
            d=7.28 if x<ROWX else 1.164
            a.box('OldBrick',x,y,8.45,d,7.298,height-8.45)
            a.box('Lead',x,y,height-.12,d+.44,7.97,.152,.034)
            for px,py,w,h in [(x,side*WALL_Y,d,.85)]+([(WESTWALL,y,.85,6.871)] if x<ROWX else []):
                a.box('PaleBrick',px,py,-.3,w,h,height+.191)
                b.box('Collision',px,py,-.43,w,h,height+.285)
                a.box('Proconnesian',px,py,.063,w+.347,h+.22,3.81,.014,c=.86,offset=True)
                bands_at=[(.58,'Verde'),(3.834,'Giallo'),(4.,'MarbleCut'),(6.398,'Limestone')]
                for z,m in bands_at:a.box(m,px,py,z,w+.438,h+.352,.152,.023,c=.93)
        a1=a.sub(ROWX-3.385,y)
        vault(a1,6.77,6.77,6.34,2.19,'Ivory','MarbleCut')
    a.mesh.save();b.mesh.save()

def phiale():
    """Polygonal basin, stem and scalloped porphyry cup. The profile and the
    four jets are illustrative. Dimensions and decoration uncertain."""
    p=Frame(Piece('Phiale'),-75.595,0)
    q=p.sub(mesh=Piece('PhialeBody','Proxy'))
    jets=p.sub(mesh=Piece('Spray',cast=False,df=False,nanite=False))
    for j,(r,h,mat) in enumerate([(4.382,.077,'MarbleCut'),(3.701,.214,'Giallo'),(3.233,.337,'Chalk')]):
        p.drum(mat,0,0,-.055,r,h+.055,n=12,b=.036,smooth=False,a=15)
        q.drum('Collision',0,0,-.19,r,h+.185,n=12,smooth=False,a=15)
    p.lathe('Proconnesian',0,0,.327,[(0,2.734),(.093,2.816),(.153,2.758),(.182,2.648),(.209,2.676),(.381,2.686),(.427,2.732),(.491,2.776),(.541,2.759),(.573,2.697),(.576,2.508),(.549,2.472),(.36,2.407),(.167,2.34),(.059,2.229)],12,smooth=False,a=15)
    p.lathe('Verde',0,0,.547,[(0,2.709),(.135,2.713)],12,smooth=False,a=15,caps=False)
    q.drum('Collision',0,0,.314,2.751,.729,12,smooth=False,a=15)
    for j in range(12):
        a=p.sub(a=j*30)
        for side in [-1,1]:
            a.box('Giallo',.535*side,2.619,.538,.037,.036,.151,.005,c=.91)
        a.rod('Gilt',(0,2.603,.611),(0,2.638,.611),.069,n=16)
    p.drum('Liquid',0,0,.659,2.481,.063,n=12,smooth=False,a=15)
    p.lathe('Porphyry',0,0,.688,[(0,.653),(.136,.536),(.222,.437),(.271,.387),(.36,.337),(.47,.32),(.519,.348),(.638,.411),(.746,.625),(.939,.848),(1.078,.915),(1.175,.924),(1.214,.887),(1.219,.811),(1.164,.786),(.999,.681),(.893,.325)],48)
    for z,r in ((1.102,.353),(1.201,.367),(1.799,.918)):
        p.ring('Gilt',0,0,z,r,.022,48,8)
    for j in range(28):
        a=p.sub(a=j*360/28)
        sweep(a,'RedMarble',[(.323,0,1.282,.035,.058),(.422,0,1.346,.059,.046),(.668,0,1.469,.075,.062),(.805,0,1.58,.076,.062),(.88,0,1.677,.057,.05),(.91,0,1.729,.017,.024)],10)
    p.drum('Liquid',0,0,1.742,.829,.139,n=48)
    p.lathe('Bronze',0,0,1.846,[(0,.142),(.082,.109),(.139,.126),(.224,.09),(.277,.072),(.291,.044)],18)
    for j in range(4):
        a=p.sub(a=j*90)
        a.rod('Bronze',(.77,0,1.724),(1.04,0,1.724),.06,n=10)
        a.rod('Gilt',(.989,0,1.724),(1.044,0,1.724),.078,n=14)
        a=jets.sub(a=j*90)
        last=(1.04,0,1.724)
        for k in range(19):
            t=(k+1)/19
            target=(1.04+.783*t,0,1.724+.244*t-1.264*t*t)
            a.rod('Jet',last,target,.022-.011*t+.003*sin(t*27),n=9)
            last=target
        for i in range(3):
            a.ring('Jet',1.82,0,.721,.11+i*.16,.006,26,5,c=.79)
        for i in range(12):
            a.round('Jet',1.82+p.rng.uniform(-.119,.17),p.rng.uniform(-.11,.11),.72+p.rng.uniform(.009,.071),p.rng.uniform(.004,.013),.033,6)
    jets.mesh.save(limit=54.)
    p.mesh.save();q.mesh.save()
def atrium_floor():
    a=Frame(Piece('AtriumFlags'))
    b=Frame(Piece('AtriumSupport','Proxy'))
    w=FACE-WESTWALL
    patterned_square(a,b,(FACE+WESTWALL)*.5,0,-.012,w,63.41,3.109,trim='RedMarble')
    for i in range(4):
        p=a.sub(-75.595,0,0,i*90)
        l=[19.621,31.179,25.585,31.179][i]
        p.slab('Black',l*.5,0,.009,l,1.216,.191,.009)
        p.slab('Proconnesian',l*.5,0,.013,l,1.121,.103,.011,c=.87,offset=True)
        p.slab('Verde',l*.5,0,.016,l,.692,.091,.009,c=.93,offset=True)
        for s in [-1,1]:p.slab('Giallo',l*.5,.441*s,.018,l,.057,.08,.004)
    a.mesh.save();b.mesh.save()
    phiale()
def southern_pavement():
    a=Frame(Piece('PatriarchalSteps'))
    b=a.sub(mesh=Piece('PatriarchalBase','Proxy'))
    x0=WESTWALL-.53;x1=19.444
    w=x1-x0;centre=.5*(x0+x1)
    # Two wide, lightly worn treads at the approach to the Patriarchate.
    # First platform meets the Augustaion at y=67.64.
    for south,north,z in [(67.66,59.927,-.315),(59.927,59.282,-.162),(59.282,35.655,-.009)]:
        y=.5*(south+north);d=south-north
        a.slab('PaleFlags',centre,y,z-.026,w+.021,d+.019,.741,c=.83)
        b.slab('Collision',centre,y,z,w+.031,d+.017,.73)
        if south<65:
            n=round(w/1.911)
            for j in range(n):
                p=a.sub(x0+w*(j+.5)/n,south-.328,z)
                p.slab('MarbleCut' if j%3==2 else 'Proconnesian',0,0,0,w/n-.011,.653,.234,.013,c=a.rng.uniform(.69,.98),chip=1.27,offset=True)
    a.slab('PaleFlags',.5*(x0+FACE),33.589,-.035,FACE-x0,4.225,.694,c=.79)
    b.slab('Collision',.5*(x0+FACE),33.589,-.013,FACE-x0,4.231,.716)
    a.slab('MarbleCut',-45.184,35.436,-.007,19.77,.516,.231,.017)
    b.slab('Collision',-45.184,35.413,-.007,19.77,.531,.42)
    for axis in (GATE2,AXIS,-86.655):
        for lo,hi,z in [(60.04,67.65,-.306),(35.617 if axis==GATE2 else 31.706,58.729,.0)]:
            n=round((hi-lo)/1.687)
            for j in range(n):
                y=lo+(hi-lo)*(j+.5)/n
                a1=a.sub(axis,y,z)
                for s in [-1,1]:
                    a1.slab('Proconnesian',s*1.033,0,0,2.058,(hi-lo)/n-.01,.185,.011,c=shade(a.rng.uniform(.763,.913),a.rng.uniform(.019,.078)),chip=.97,offset=True)
                    a1.slab('Porphyry',s*2.162,0,.006,.175,(hi-lo)/n-.008,.173,.009,c=.8,offset=True)
                    a1.slab('Cream',s*2.429,0,.005,.346,(hi-lo)/n-.008,.173,.01,c=.82,offset=True)
    # Planted enclosures with a low stone curb leave the two axial paths clear.
    for x,y,sx,sy in [(-73.6,44.81,13.452,15.27),(-94.6,46.532,7.121,14.371)]:
        p=a.sub(x,y,-.011)
        p.slab('Dust',0,0,.216,sx,sy,.441,.03,c=.49)
        for i in range(4):
            h,d=(sx,sy) if i%2==0 else (sy,sx)
            r=p.sub(a=90*i)
            n=round(h/1.42)
            r.box('Blocks',0,d*.5,-.107,h+.32,.426,.429,.019,c=.78)
            for j in range(n):
                r.box('Limestone',((h+.48)/n)*(j+.5-n*.5),d*.5,.311,(h+.48)/n-.012,.539,.174,.019,c=p.rng.uniform(.76,.94),chip=.948,offset=True)
        b.box('Collision',x,y,-.249,sx+.499,sy+.499,.741)
        for s in [-1,1]:
            p.instance('BenchMarble',1.81*s,sy*.5+1.011,0,180.,1.,66.)
            b.box('Collision',x+s*1.81,y+sy*.5+1.011,-.033,2.12,.614,.533)
    a.mesh.save();b.mesh.save()
def court_gate(p,q,big=True):
    """Frame an existing 4.75 m opening on the outside of a stoa."""
    for s in [-1,1]:
        x=s*3.72
        p.box('OldBrick',x,.145,-.326,2.773,1.189,8.754,.028,chip=.42)
        q.box('Collision',x,.17,-.408,2.788,1.137,8.918)
        p.box('Proconnesian',x,.743,-.012,2.941,.524,.522,.024,chip=.91)
        p.box('Verde',x,.78,.483,2.933,.553,.136,.011,c=.83)
        panel(p,x,.787,.671,2.51,4.626,'Giallo','RedMarble','Proconnesian')
        p.box('Cream',x,.833,5.149,2.719,.298,.318,.019)
        rosette(p,x,.748,6.541,.748,'Gilt','Verde' if big else 'Porphyry')
        if big:
            p.instance('MarkerRose',s*2.791,1.348,0)
            p.instance('MarkerWhite',s*4.761,1.348,0)
            for u in (2.791,4.761):supports(q,u*s,1.348,0,.331,5.7)
            p.box('Proconnesian',x,1.104,5.317,3.168,1.583,.377,.018,c=.916)
            p.box('Porphyry',x,1.086,5.667,3.237,1.431,.119,.012,c=.818)
    p.spandrel('OldBrick',0,.053,3.962,2.375,1.33,8.454)
    p.arch('Giallo',0,.667,3.962,2.18,.517,.617,n=24)
    p.voussoirs('Proconnesian',0,.927,3.962,2.203,.249,.521,21,'RedMarble',3)
    p.arch('MarbleCut',0,.917,3.962,2.744,.345,.116,n=25)
    p.arch('Gilt',0,1.086,3.962,2.788,.05,.039,n=24)
    p.box('MarbleCut',0,.56,7.261,10.229,.625,.157,.015)
    p.box('RedMarble',0,.704,7.423,10.241,.388,.533,.018,c=.88)
    for k in range(29):
        p.box('Giallo',(k-14)*.349,.918,7.498,.273,.061,.387,.009,c=.83,chip=.63)
        p.box('Verde',(k-14)*.349,.958,7.561,.159,.039,.253,.011,c=.79)
    bands(p,10.728,7.958,.435,1.661,1.2)
    if big:
        p.profile('RedBrick',[(-5.286,8.414),(5.286,8.414),(0,11.187)],.396,2.411)
        # One continuous XZ section through the ridge. The depth runs
        # back over the brick gable, independent of the fascia thickness.
        def rake(material,run,base,thickness,depth):
            eave=base-run*(11.187-8.414)/5.286
            p.profile(material,[(-run,eave),(0,base),(run,eave),
                (run,eave+thickness),(0,base+thickness),(-run,eave+thickness)],.396,depth)
        rake('Chalk',5.558,11.169,.247,2.621)
        rake('Lead',5.713,11.404,.113,2.906)
        rosette(p,0,1.637,9.273,.771,'Chalk','RedMarble')
        p.box('Bronze',0,.869,11.374,.481,.464,.223,.018)
        cross_finial(p,0,.869,11.584,1.54)
    p.instance('SpindleLamp',0,.415,4.067,k=2.19,limit=79.)
    p.rod('Bronze',(0,.415,4.916),(0,.415,6.633),.014,n=8)
    lamp(p.pt(0,.424,4.422),'Oil',139.,595,2370)
def gateways():
    # Same transformation as forum.courtyard. Close the open corners and
    # provide a recessed entry to the former ceremonial square.
    a=Frame(Piece('OuterHouse'))
    b=a.sub(mesh=Piece('OuterHouseFoot','Proxy'))
    for i in range(4):
        p=a.sub(-40,108,-.31,90*i)
        q=b.sub(-40,108,-.31,90*i)
        n=22 if i%2==0 else 14
        d=33.25 if i%2==0 else 52.25
        gaps=[(6,10),(8,),(9,15),(5,)][i]
        for j in gaps:
            u=(j+.5-n*.5)*4.75
            court_gate(p.sub(u,-d-5.839,0,180),q.sub(u,-d-5.839,0,180),i==3)
        for j in range(n):
            u=(j+.5-n*.5)*4.75
            if j in gaps:continue
            r=p.sub(u,-d-5.818,0,180)
            for k in range(5):
                r.box('Limestone',0,.046,1.551+k*1.614,4.773,.198,.183,.004,c=.79,offset=True)
            r.box('Blocks',0,.064,-.344,4.777,.321,1.544,.019,c=.841)
            r.box('Limestone',0,.147,1.114,4.754,.425,.228,.026,c=.79,chip=.72)
            r.box('RedBrick',0,.197,1.316,.663,.392,7.791,.017,c=.907)
            r.box('Proconnesian',0,.147,8.713,4.831,.588,.274,.022,c=.883)
            if i==3 and min(abs(j-k) for k in gaps)>1:
                for s in [-1,1]:blind_arch(r,s*1.116,.158,1.883,1.397,3.779,'PaleBrick','Battered')
        a.mesh.flush()
    for u,v in product([-1,1],repeat=2):
        x=-40+u*(52.25+2.75);y=108+v*(33.25+2.75)
        p=a.sub(x,y,-.31)
        for cx,cy,w,d in [(2.75*u,0,.848,6.269),(0,2.75*v,6.27,.849)]:
            p.box('OldBrick',cx,cy,-.51,w,d,10.381)
            p.box('MarbleCut',cx,cy,.051,w+.28,d+.288,3.179,.015,c=.88)
            p.box('RedMarble',cx,cy,.657,w+.391,d+.378,.311,.016)
            p.box('Limestone',cx,cy,3.216,w+.419,d+.416,.437,.023,c=.94)
            b.box('Collision',x+cx,y+cy,-.513,w+.18,d+.18,10.)
        p.box('RedBrick',0,0,8.481,6.167,6.167,1.362)
        p.box('Cream',0,0,9.507,6.589,6.589,.269,.021)
        p.box('Lead',0,0,9.741,6.771,6.771,.167,.013)
        # Each groin ends in a transverse arch. Carry the two exposed
        # springers over the shared corner column and into the rear wall.
        # Previously the bare vault stopped in mid air above the capital.
        vault(p,5.5,5.5,5.833,2.692,'Milk','Giallo',11)
        for angle in (90*u,90+90*v):
            f=p.sub(a=angle).sub(y=2.685)
            f.spandrel('OldBrick',0,0,5.47,2.75,.501,8.633,32,c=.856,rise=2.62)
            f.arch('Limestone',0,.019,5.467,2.703,.586,.219,n=33,rise=2.581)
            f.voussoirs('RedBrick',0,.287,5.467,2.671,.163,.243,31,'Pavonazzetto',5,rise=2.563)
            f.box('MarbleCut',0,.054,8.278,5.577,.689,.241,.015,c=.863)
        p.box('Pavonazzetto',-u*2.75,-v*2.75,5.421,.995,.995,.256,.028,c=.911)
        p.box('Chalk',-u*2.75,-v*2.75,5.657,.823,.823,.225,.021,c=.868)
        for dx,dy in ((2.75*u,-2.75*v),(-2.75*u,2.75*v)):
            p.box('Limestone',dx,dy,5.13,1.094,1.044,.349,.018,c=.824)
            p.box('RedBrick',dx,dy,3.512,.811,.793,1.689,.018,c=.792)
        roundroof(p,3.029,0,9.832,top=.731,n=20)
    a.mesh.save();b.mesh.save()
def precinct_routes():
    stops=[
        stop('FromCourt',AXIS,78.723,-.319,6,-90,1.76),
        stop('Rise',AXIS,64.238,-.315,2,-91,1.14,False),
        stop('Garden',AXIS,54.865,-.009,6,-94,1.06,False),
        stop('South',AXIS,36.684,0.,8,-94,1.13,False),
        stop('Fountains',AXIS,21.668,0.,5,-122,1.41,False),
        stop('Cup',-72.278,2.627,.077,0,-141,1.4,False),
        stop('OverWater',-72.415,1.369,.214,-13,-152,1.4,False),
        stop('Front',-71.053,4.68,0.,19,-14,1.2,False),
        stop('_AtGate',AXIS,21.04,0.,5,88,.05,False),
        stop('Portico',AXIS,29.431,0.,8,179,1.4,False),
        stop('Steps',AXIS,57.131,0.,-3,92,1.13,False),
        stop('Monument',AXIS,65.71,-.315,22,84,1.38,False),
        stop('Returned',AXIS,78.72,-.319,8,83,1.31,False)]
    inspection('Passage',stops)
    inspection('Garden',[
        stop('Gates',-122.624,115.216,-.381,7,-2,1.88),
        stop('Plan',-94.6,.07,0.,13,0,1.3),
        stop('West',-70.734,-7.927,0.,6,152,1.2),
        stop('Quarter',-89.19,21.921,0.,12,-36,1.25),
        stop('Aisle',-88.813,27.84,0.,8,0,1.33),
        stop('Fountain',-77.91,-2.36,.214,-12,48,1.31),
        stop('Corner',-97.315,15.608,0.,4,-90,1.3),
        stop('Baptism',-61.227,41.351,0.,10,-9,1.41),
        stop('Empire',-53.57,61.84,-.315,12,106,1.08)])
def precinct():
    mosaic_gold();gateways();southern_pavement();atrium_walks();atrium_floor();precinct_routes()
