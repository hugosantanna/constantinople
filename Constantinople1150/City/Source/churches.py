"""Landmark silhouettes and ornament. Dimensions in metres.
The Holy Wisdom exterior is a study of mass and materials, not a measured mesh.
"""
from model import *
def cross(p,x,y,z,size,angle=0,level=1):
    b=p.sub(x,y,z,angle,size)
    b.box(0,0,0,.077,1,.077,GOLD,'gilt',lod=level)
    b.box(0,.62,0,.59,.074,.078,GOLD,'gilt',lod=level)
    for i in [-1,1]:b.box(i*.286,.592,0,.035,.135,.081,GOLD,'gilt',lod=level+1)
    b.drum(0,0,0,.18,.15,METAL,'bronze',8,level+1)
def window(p,x,y,z,w,h,angle=0,lod=1,trim=STONE,grille=True,c=GLASS):
    """An inset with stone sill, baked dark reveal, brick archivolt and lattice."""
    b=p.sub(x,y,z,angle)
    b.put(arch(.28,8),0,-.07,.025,w+.20,h+.18,.095,SHADE,'slate',lod=lod)
    b.put(arch(.28,8),0,0,.08,w,h,.061,c,'glass',lod=lod+1)
    b.put(frame(.14,10),0,.72*h,.094,w+.38,.28*h+.22,.23,trim,'brick',lod=lod+1)
    b.box(0,-.15,.11,w+.39,.15,.37,trim,'ashlar',lod=lod+1)
    for s in [-1,1]:b.box(s*(w/2+.11),-.05,.08,.15,.72*h+.08,.18,trim,'brick',lod=lod+1)
    if grille:
        for j in [-.25,0,.25]:b.box(j*w,.01,.13,.058,h*(.90 if j else .995),.075,CHALK,'marble',lod=lod+2)
        for j in [.22,.46,.71,.855]:b.box(0,j*h,.14,w*(.84 if j>.8 else 1),.045,.05,CHALK,'marble',lod=lod+2)
def mould(p,x,y,z,w,d,c=IVORY,lod=1):
    p.box(x,y,z,w+.24,.19,d+.24,c,'ashlar',lod=lod)
    p.box(x,y+.2,z,w+.46,.17,d+.46,tint(c,.97),'slab',lod=lod)
    p.box(x,y+.38,z,w+.58,.13,d+.58,c,'marble',lod=lod+1)
def base_column(p,x,y,z,r,h,level=1,col=IVORY,stone='marble',style=1):
    p.box(x,y,z,2.88*r,.62*r,2.88*r,CHALK,'marble',lod=level)
    p.drum(x,y+.57*r,z,2.68*r,.59*r,IVORY,'marble',12,min(level+1,3))
    p.put(turn(12,.90,True),x,y+.69*r,z,r*2,h-2.18*r,r*2,col,stone,lod=level)
    p.drum(x,y+h-1.94*r,z,2.28*r,.36*r,GOLD if style==2 else STONE,'bronze' if style==2 else 'marble',12,level+1)
    p.put(taper4(1.45),x,y+h-1.54*r,z,2.12*r,1.16*r,2.12*r,CHALK,'marble',lod=level)
    p.box(x,y+h-.4*r,z,3.34*r,.4*r,3.34*r,IVORY,'marble',lod=level+1)
def colonnade(p,n,l,h,d,back=True,c=CHALK,roofcolor=ROOF,arches=True,level=1,r=.26):
    bay=l/n
    # Local front faces positive z. Keep the supports until the roof drops out.
    if back:p.box(0,-.12,-d*.5,l+.2,h+.39,.38,c,'band')
    else:p.box(0,h-.45,0,l,.46,d*.27,IVORY,'ashlar',lod=level)
    p.deck(0,.12,0,l,d,STONE,'pave',depth=.54,lod=level)
    if roofcolor:
        p.houseRoof(0,h+.17,0,l+.62,.32+d*.22,d+.72,roofcolor,style=.46)
        p.box(0,h,0,l+.42,.22,d+.42,c,'slab',lod=level)
    for j in range(n+1):
        x=bay*j-l*.5
        spring=h-bay*.40-.2 if arches else h-.2
        base_column(p,x,.12,d*.4,r,spring-.1,level)
        if arches and j<n:
            p.put(spandrel(8),x+bay/2,spring,d*.4,bay+.01,h-spring+.03,2.62*r,c,'brick',lod=level)
            p.put(frame(.13,8),x+bay/2,spring,d*.4+1.42*r,bay+.1,(h-spring)*.96,.16,IVORY,'ashlar',lod=level+1)
        if j<n and back:
            p.box(x+bay/2,.08,-d*.5+.21,bay*.75,h*.63,.065,0x634d38,'oak',lod=level+1)
    p.box(0,h-.19,d*.4,l+.15,.26,r*3.24,STONE,'slab',lod=level)
def fountain(p,x,z,s):
    b=p.sub(x,0,z,0,s)
    b.drum(0,0,0,6.5,.22,IVORY,'marble',16,1)
    b.drum(0,.22,0,5.4,.52,STONE,'marble',16,1)
    b.drum(0,.73,0,4.9,.035,0x5a9391,'pool',16,1)
    b.drum(0,.7,0,.92,1.4,0xb7ac8a,'marble',12,1)
    b.put(turn(16,2.0),0,1.6,0,1.46,.48,1.46,CHALK,'marble',lod=2)
    b.drum(0,2.07,0,2.75,.07,0x709d99,'pool',16,2)
    b.drum(0,2.10,0,.24,.69,GOLD,'bronze',8,2)
def atrium(p,x,z,w,d,h=6.3,aisle=5.1):
    b=p.sub(x,0,z)
    b.deck(0,.03,0,w+1,d+1,0xd1bf99,'pave',depth=5)
    for sign in [-1,1]:
        colonnade(b.sub(0,0,sign*(d-aisle)*.5,180 if sign>0 else 0),round(w/4.75),w,h,aisle,True,STONE,ROOF)
    colonnade(b.sub(-(w-aisle)/2,0,0,-90),round((d-2*aisle)/4.75),d-2*aisle,h,aisle,True,STONE,ROOF)
    colonnade(b.sub((w-aisle)/2,0,0,90),round((d-2*aisle)/4.75),d-2*aisle,h,aisle,False,STONE,ROOF)
    b.put(arch(.34),-w*.5-.13,0,0,3.4,5.0,.25,SHADE,'oak',90,1)
    fountain(b,0,0,w/42)
    for j in [-1,1]:
        for k in [-1,1]:
            b.box(.23*w*j,.04,.24*d*k,w*.20,.10,d*.135,0x798448,'earth',lod=1)
            tree(b,w*.23*j,d*.24*k,.96,0,.12)
def radial_ribs(p,r,h,n,portion=360,color=LEAD_DARK,level=1,width=.135):
    # Ribs follow the profile, with additional concentric sheet seams in the texture.
    for i in range(n+(1 if portion<360 else 0)):
        b=p.sub(0,0,0,(i/n-.5)*portion)
        steps=9 if r>10 else 6
        prev=(r,.025,0)
        for j in range(1,steps+1):
            a=j/steps*1.49
            cur=(r*cos(a),h*sin(a)+.031,0)
            b.beam(prev,cur,width,color,'lead',level)
            prev=cur
def cupola(p,x,y,z,d,drumh,capheight,count,stone=CHALK,cladding=LEAD,tall=False):
    q=p.sub(x,y,z)
    r=d*.5;material='clay' if cladding in (SUNBAKED,ROOF,RUST) else 'lead'
    q.drum(0,0,0,d,drumh,stone,'brick',count)
    q.drum(0,.04,0,d*1.045,.26,IVORY,'slab',count)
    q.drum(0,drumh-.14,0,d*1.036,.24,STONE,'slab',count)
    q.put(dome(count,9 if d>16 else 6),0,drumh,0,d*1.055,capheight,d*1.055,cladding,material)
    arc=d*math.sin(pi/count);spanw=arc*(.64 if d>25 else .5)
    for i in range(count):
        b=q.sub(0,0,0,(i+.5)*360/count)
        # This local facade is at +z, so offset by half an angular step for a flat face.
        plane=r*math.cos(pi/count)
        b.put(arch(.25,7),0,drumh*.12,plane+.012,spanw,drumh*.76,.08,GLASS,'glass',lod=0 if d>25 else 1)
        b.put(frame(.18,8),0,drumh*.69,plane+.052,spanw+.28,drumh*.22+.16,.19,IVORY,'brick',lod=1 if d>25 else 2)
        b.box(0,drumh*.1,plane+.09,spanw+.22,.13,.27,IVORY,'ashlar',lod=2)
        b.box(0,drumh*.13,plane+.088,.068,.74*drumh,.06,CHALK,'marble',lod=2)
        if tall or d>18:
            leg=q.sub(0,0,0,i*360/count)
            leg.put(SLOPE,0,.06,r+.24,1.,drumh*.82,arc*.34,stone,'brick',90,1)
            leg.box(0,.05,r+.37,arc*.34,.27,.92,CHALK,'ashlar',lod=1)
    radial_ribs(q.sub(0,drumh,0),r*1.055,capheight,count,level=1 if d>19 else 2,width=max(.095,d*.005))
    cross(q,0,drumh+capheight-.075,0,clamp(d*.128,1.25,3.9),level=0 if d>14 else 1)
def halfdome(p,x,y,z,d,h,a,c=LEAD,n=20):
    q=p.sub(x,y,z,a)
    q.put(dome(n,8,180),0,0,0,d,h,d,c,'lead')
    radial_ribs(q,d/2,h,n,180,level=1 if d>18 else 2)
    for j in range(n):
        b=q.sub(0,0,0,-90+180*(j+.5)/n)
        b.box(d*.5*cos(pi*.5/n),-.25,0,.39,.32,d*sin(pi*.5/n)+.07,IVORY,'marble',lod=1)
def apse(p,x,y,z,r,h,walls=7,scale=1):
    b=p.sub(x,y,z,0,scale)
    b.drum(0,0,0,r*2,h,0xc18a67,'band',walls*2,a=90/walls)
    b.drum(0,h-.38,0,r*2+.64,.43,CHALK,'ashlar',walls*2,a=90/walls)
    halfdome(b,0,h,0,r*2+.68,r*.94,0,LEAD,walls*2)
    for j in range(walls):
        q=b.sub(0,0,0,((j+.5)/walls-.5)*180-90)
        t=r*cos(pi/(2*walls))
        window(q,0,.35*h,t+0.028,2*r*sin(pi/(2*walls))*.68,.50*h,grille=r>5)
        q.box(0,h*.31,t,2*r*sin(pi/(2*walls))+.09,.32,.31,CHALK,'slab',lod=1)
        if r>5:window(q,0,h*.07,t+.025,r*.22,h*.17,grille=False)
def sophia_exterior(p):
    """Main X axis is the 123.5° azimuth to the apse. Side walls at ±34.75.
    Set the crown of the lead skin at 56 m before the cross. Keep cupola and
    lower exedrae visually distinct. No Ottoman buttress wings or minarets.
    """
    p.deck(-2,.115,0,102,81,0xcfbfa1,'pave',depth=5.4)
    p.box(-1.4,0,0,74.4,20.98,69.5,0xd1a17b,'band')
    for side in [-1,1]:
        q=p.sub(0,0,0,180 if side<0 else 0)
        q.box(-1.4*side,0,26.0,74.6,21.45,17.54,0xdec3a0,'lime')
        # Gallery cornice encloses floor at 13.4 m.
        for y,w,h,c in [(.02,.38,1.7,0xb3a083),(1.68,.44,.31,CHALK),(12.55,.42,.39,STONE),(13.13,.63,.29,IVORY),(20.84,.8,.42,CHALK)]:
            q.box(-1.4*side,y,34.76,74.6,h,w,c,'ashlar',lod=1)
        q.put(SLOPE,-1.4*side,21.37,26.0,17.93,3.8,75.2,LEAD,'lead',90)
        for j in range(-7,8):
            if abs(j) in (3,4):continue
            x=j*4.68-1.4*side
            window(q,x,3.7,34.79,2.72,6.45,trim=0xc89374)
            window(q,x,14.04,34.79,2.93,5.69,trim=0xcb9a77)
            q.box(x+2.33,1.9,34.81,.68,18.75,.58,CHALK,'brick',lod=1)
        # High tympanum, curving archivolt and two horizontal rows of light.
        q.put(fan(32),0,23.78,17.29,34.75,16.54,2.85,0xd0a179,'brick')
        q.put(frame(.094,28),0,23.63,18.73,34.84,16.63,.65,LEAD,'lead')
        q.put(frame(.05,32),0,23.22,18.84,31.54,15.19,.63,0xbc7957,'brick',lod=1)
        q.box(0,20.9,17.42,32.5,3.4,2.95,0xc59577,'brick')
        for row,y,w,h,n in ((0,23.94,2.42,5.45,7),(1,30.72,2.35,4.4,5)):
            for i in range(n):
                u=(i-(n-1)/2)*3.66
                window(q,u,y,18.93,w,h*(1.-.24*abs((i-(n-1)/2)/(n*.5))**2),trim=STONE)
        for y,l in ((23.8,31.6),(29.92,26.9)):
            q.box(0,y,18.91,l,.29,.56,STONE,'ashlar',lod=1)
        # Great piers continue above the aisles. Capped stepped masses, no flying
        # buttresses copied from later enlargements.
        for s in [-1,1]:
            x=s*15.38
            q.box(x,0,25.45,7.7,30.35,19.52,0xc69a79,'band')
            q.box(x,0,34.87,6.8,24.29,3.27,0xc6a987,'brick')
            q.box(x,23.57,32.39,6.69,3.93,5.68,0xdbb28a,'band')
            q.put(SLOPE,x,24.25,35.84,1.9,2.65,6.94,LEAD,'lead',90)
            q.box(x,29.25,21.18,6.56,6.21,10.39,0xcfaa83,'brick')
            q.houseRoof(x,30.34,29.58,12.36,1.45,8.02,LEAD,90,surf='lead')
            q.houseRoof(x,35.37,21.36,11.36,1.84,7.12,LEAD,90,surf='lead')
            q.box(x,35,17.92,5.58,4.7,5.7,0xcfaa83,'band')
            q.houseRoof(x,39.68,17.92,6.1,1.51,6.29,LEAD,surf='lead',style=.04)
            for y in (2,12.9,20.9,23.79):
                q.box(x,y,34.87,7.03,.33,3.6,CHALK,'ashlar',lod=1)
            for u in [-1,1]:
                q.box(x+u*2.35,1.,36.5,.68,22.9,.51,WARM,'ashlar',lod=1)
                window(q,x+u*.92,14.58,36.53,1.02,3.25,grille=False)
                window(q,x+u*1.47,26.6,35.23,1.35,2.49,grille=False)
            q.box(x,31.6,21.04,6.88,.27,10.87,IVORY,'ashlar',lod=1)
            q.box(x,36.1,17.92,5.76,.25,5.84,IVORY,'ashlar',lod=1)
        # Hemispherical steps along the liturgical axis.
        for s in [-1,1]:
            q.drum(26.7,19.8,s*12.46,16.38,4.19,0xbf8762,'brick',20)
            q.put(dome(20,6),26.7,23.91,s*12.46,16.93,7.57,16.93,tint(LEAD,.95),'lead')
            radial_ribs(q.sub(26.7,23.91,s*12.46),8.47,7.57,18,level=2)
        q.drum(15.47,19.7,0,32.5,5.32,0xca9470,'band',40)
        halfdome(q,15.47,25.,0,33.26,15.32,0,LEAD,20)
        # The upper narthex / apse clerestory.
        q.box(33.7,20.9,0,5.1,3.52,14.58,0xc49e79,'brick')
        for sign in [-1,1]:
            for j in range(3):
                z=sign*(19.02+j*4.18)
                for y,h in ((3.4,6.3),(14.2,4.86)):
                    window(q,35.86 if side>0 else 38.64,y,z,2.64,h,-90)
    p.put(fan(28),0,23.71,0,33.8,16.49,32.94,0xca9c78,'brick',90)
    p.box(0,24.0,0,31.3,14.5,31.3,0xc9a080,'brick')
    p.drum(0,38.71,0,34.04,1.3,IVORY,'ashlar',40)
    cupola(p,0,39.84,0,33.45,4.9,11.26,40,0xd0ad86,LEAD,True)
    apse(p,35.1,0,0,8.5,24.7,5)
    # Two narthexes and the western forecourt, with a lower outer roof.
    p.box(-39.34,.1,0,8.1,21.8,65.8,0xe0c19b,'band')
    p.houseRoof(-39.34,21.84,0,66.32,2.15,8.8,LEAD,90,surf='lead',style=.46)
    p.box(-46.,.01,0,5.71,11.66,66.3,CHALK,'ashlar')
    p.put(SLOPE,-46.17,11.52,0,6.83,2.62,67.42,LEAD,'lead',180)
    for j in range(-4,5):
        posz=j*6.73
        window(p,-43.45,14.7,posz,3.54,5.62,90)
        window(p,-48.94,1.1,posz,3.43,7.46,90,trim=IVORY,grille=False,c=SHADE)
    atrium(p,-71,0,44,64,6.89,5.72)
    for sign in [-1,1]:
        for x in [-31,30]:
            z=31.8*sign
            p.box(x,-.2,z,9.86,23.6,10.,0xd5b68c,'band')
            p.houseRoof(x,23.35,z,10.62,2.18,10.8,LEAD,surf='lead',style=.025)
            for y in [5,12,18]:window(p,x,y,z+sign*5.06,1.84,2.82,0 if sign>0 else 180,trim=CHALK)
            mould(p,x,22.96,z,9.86,10.,IVORY)
    # Detached round treasury and baptistery, on opposite flanks.
    p.drum(30,-1,-43,13.7,14.8,0xba8b72,'band',24)
    p.drum(30,12.8,-43,14.05,.58,IVORY,'ashlar',24)
    p.drum(30,1,-43,14.19,.55,CHALK,'ashlar',24)
    for j in range(12):
        b=p.sub(30,0,-43,j*30+7.5)
        window(b,0,7.84,6.82,1.22,3.5,trim=CHALK)
        b.box(1.73,.4,6.6,.66,12.25,.63,WARM,'ashlar',-15,1)
    p.put(dome(24,8),30,13.75,-43,14.2,5.83,14.2,LEAD,'lead')
    p.box(-33.3,-1,43.2,15,10.1,15,0xd4b794,'brick')
    mould(p,-33.3,8.65,43.2,15,15)
    for i in range(4):
        b=p.sub(-33.3,0,43.2,90*i)
        b.box(0,.14,7.55,15.5,1.14,.46,CHALK,'ashlar')
        for j in [-4.64,0,4.64]:
            window(b,j,3.21,7.52,2.36,4.16,trim=SUNBAKED)
            b.put(frame(.11),j,6.05,7.55,4.12,2.21,.49,STONE,'brick',lod=1)
            for s in [-1,1]:b.box(j+s*1.92,1.08,7.64,.41,5.04,.45,WARM,'brick',lod=1)
    cupola(p,-33.3,9.02,43.2,13.8,2.37,5.4,12)
    # Reference for later attachment of the patriarchal complex.
    colonnade(p.sub(0,0,39.7),9,44.0,5.54,5.24,True,CHALK,LEAD)
    for j in [-1,1]:
        tree(p,42,j*29,1.4,0);tree(p,45,j*32,1.1,0)

def apsed_arm(p,length,width,height,roofdrop=2.4,ends=True,style=0):
    # End projects along local +X. Barrel vault runs longitudinally.
    end=length
    stone=CHALK if style==0 else (0xc08461 if style==1 else 0xb17758)
    p.box(length*.5,-1,0,length,height+1,width,stone,'band')
    p.put(fan(14),length*.5,height,0,width+.66,roofdrop,length+.62,LEAD,'lead',90)
    p.put(fan(12),length,height-.18,0,width*.97,roofdrop*.93,.5,stone,'brick',90,1)
    if ends:
        apse(p,length,0,0,width*.245,height*.79,5)
    for side in [-1,1]:
        step=length/max(2,round(length/4.1))
        for j in range(round(length/step)):
            window(p,(j+.5)*step,.49*height,side*(width/2+.012),step*.5,.37*height,0 if side>0 else 180,2,trim=STONE,grille=False)
        p.box(length*.5,height-.33,side*width*.5,length,.35,.51,IVORY,'marble',lod=1)
        p.box(length*.5,.36*height,side*width*.5,length,.28,.36,CHALK,'brick',lod=1)
def minor(p,kind='cross',variant=0):
    # Cross-in-square, with three apses, barrel arms and a windowed drum.
    stone=choose((0xca9872,0xbd815e,0xce9a7a,0xac674a,0xe0b18c))
    p.deck(-1,.115,0,26,20,CHALK,'slab',3.8)
    p.box(0,-1,0,18.2,9.4,15.2,stone,'band')
    p.houseRoof(0,8.26,0,19.1,2.64,15.96,ROOF)
    p.box(-11,-1,0,4.05,8.41,16.26,STONE,'band')
    p.houseRoof(-11,7.4,0,16.87,1.91,4.66,ROOF,90)
    for side in [-1,1]:
        apse(p,9.0,0,side*5.08,2.23,6.61,3)
        for j in range(4):
            window(p,-6.73+4.5*j,1.87,side*7.67,1.52,4.25,0 if side==1 else 180,2,trim=WARM,grille=False)
        window(p,-13.1,2.62,side*5.5,1.38,3.3,90,2)
    window(p,-13.11,.36,0,2.64,5.1,90,1,grille=False,c=SHADE)
    for a in [0,90,180,270]:
        q=p.sub(0,0,0,a)
        apsed_arm(q,9.37 if a%180==0 else 8.1,6.6,10.22,2.83,a==0,1)
    p.box(0,10.,0,7.27,3.24,7.27,stone,'brick')
    cupola(p,0,12.42,0,7.58,3.67,3.23,12,stone,LEAD if variant!=1 else RUST)
    if variant==2:
        for side in [-1,1]:
            for k in [-1,1]:cupola(p,5.63*side,9.,5.1*k,3.46,1.92,1.5,8,WARM,RUST)
def basilica(p):
    p.deck(-3,.06,0,47,31,0xdccca9,'pave',5)
    p.box(-2,-1,0,37,11,23.6,0xc69572,'band')
    p.houseRoof(-2,9.96,0,38,5.21,24.6,ROOF,style=.42)
    p.box(-1,1,0,35,14,11.9,STONE,'brick')
    p.houseRoof(-1,14.94,0,36,4.37,13.23,ROOF,style=.46)
    for sign in [-1,1]:
        for i in range(-4,5):
            x=i*3.78-1.77;an=0 if sign>0 else 180
            window(p,x,3.74,sign*11.8,1.65,4.48,an,2,trim=CHALK,grille=False)
            window(p,x,12.89,sign*6.05,1.53,1.89,an,2,trim=WARM,grille=False)
    apse(p,16.54,0,0,5.55,10.72,5)
    colonnade(p.sub(-22,0,0,90),6,23.3,6.3,4.5)
def eirene(p):
    p.deck(0,.08,0,67,44,IVORY,'slab',4)
    p.box(0,-.38,0,54,16.62,34.82,0xcd9f7b,'band')
    p.houseRoof(0,16.21,0,54.8,5.12,36.02,LEAD,surf='lead',style=.38)
    p.box(-4,16,0,44.1,4.55,18.9,0xd3a780,'band')
    p.put(fan(18),-5,20.4,0,20.27,5.82,44.4,LEAD,'lead',90)
    cupola(p,7,23.48,0,17.4,4.21,7.16,20,WARM)
    p.put(dome(24,8),-12.24,23,0,20.8,5.9,20.2,LEAD,'lead')
    radial_ribs(p.sub(-12.24,23,0),10.45,5.9,16)
    p.box(-30.,0,0,7.,10.46,34.77,0xd6aa81,'brick')
    p.houseRoof(-30.,10.38,0,35.66,2.62,8.3,ROOF,90)
    apse(p,26,0,0,6.78,17.2,5)
    halfdome(p,17.,19.46,0,21.23,6.94,0)
    for s in [-1,1]:
        for i in range(11):
            x=-23.54+i*4.7
            for y,h in ((2,4.8),(9.82,5.05)):
                window(p,x,y,s*17.46,2.56,h,0 if s>0 else 180,1,trim=CHALK)
            p.box(x+2.09,0,s*17.57,1.14,16.7,.83,0xb78d72,'brick',lod=1)
        p.box(0,8.5,s*17.52,54.1,.46,.65,STONE,'ashlar',lod=1)
    atrium(p,-45.5,0,24.4,33.6,5.37,3.45)
def apostles(p):
    # Five domes and the eastern and western mausolea are separate masses.
    p.deck(0,.11,0,112,99,0xcbb589,'pave',10)
    for angle in [0,90,180,270]:
        b=p.sub(0,0,0,angle)
        leg=38 if angle==180 else 33.6
        b.box(leg*.5,0,0,leg,17,27.6,0xcc9a74,'band')
        b.houseRoof(leg*.5,17,0,leg+1,3.26,28.5,LEAD,surf='lead')
        apsed_arm(b,leg,18.7,22.2,5.6,angle==0)
        b.box(21,17,0,17,8,17,0xcf966c,'brick')
        cupola(b,21.,25,0,16.88,4.64,7.9,20,WARM)
        for sign in [-1,1]:
            for i in range(4):
                u=15.8+i*4.74
                window(b,u,10.41,sign*13.86,2.54,5.35,0 if sign>0 else 180)
                window(b,u,2.5,sign*13.86,2.46,5.53,0 if sign>0 else 180,2,grille=False)
                b.box(u+2.08,0,sign*13.84,.98,16.7,.99,0xdfbb94,'ashlar',lod=1)
        if angle!=0:
            for j in [-2,-1,0,1,2]:window(b,leg+.08,14.,3.36*j,2.07,6.25,-90)
    p.box(0,15.,0,20.3,14.4,20.3,CHALK,'band')
    cupola(p,0,29.4,0,21.1,5.06,9.47,24,STONE)
    atrium(p,-52.3,0,28.5,53,6.,4.36)
    for j in (-1,1):
        x,z=34,j*29
        p.drum(x,0,z,23.,13.8,WARM,'band',16)
        p.drum(x,13.6,z,23.6,.7,CHALK,'ashlar',16)
        if j<0:p.put(turn(16,.13),x,14.3,z,23.9,6.86,23.9,LEAD,'lead')
        else:p.put(dome(16,6),x,14.3,z,23.9,5.83,23.9,LEAD,'lead')
        for i in range(16):window(p.sub(x,0,z,(i+.5)*22.5),0,5.8,11.33,2.47,5.27,lod=2,grille=False)
        colonnade(p.sub(-4,0,j*45,180 if j>0 else 0),21,98,6.13,4.74)
        for i in range(6):tree(p,-26+i*7,j*38,.96,0,.2)
def pantokrator(p):
    p.deck(-2,.115,0,60,70,STONE,'pave',6.)
    # Three parallel churches, the middle one a narrower funerary chapel.
    for off,length,width,h,r in [(-14,30,16.14,12.32,8.28),(0,26,11.95,11.2,7.32),(15.21,32.2,18.88,14.21,10.3)]:
        q=p.sub(0,0,off)
        q.box(-1,0,0,length,h,width,0xc18c64,'band')
        q.houseRoof(-1,h,0,length+.81,3.22,width+.84,LEAD,surf='lead')
        apsed_arm(q,length*.5-1,width*.51,h+2,3.23,True,1)
        for j in [-1,1]:
            apse(q,length*.5-1,0,j*width*.327,width*.143,h*.71,3)
            if off*j>0:
                for i in range(6):
                    for y in (2.3,h-5.38):window(q,-12.1+i*4.51,y,j*(width/2+.04),2.25,4.05,0 if j>0 else 180,lod=2,trim=SUNBAKED)
        cupola(q,3.,h+4.52,0,r,4.83,r*.4,12,WARM,LEAD)
        if off>=0:cupola(q,-7.8,h+3,0,r*.76,2.77,r*.31,12,WARM,LEAD)
    p.box(-18.1,0,1,7.56,10.,47.97,WARM,'brick')
    p.houseRoof(-18.1,10,1,48.24,2.81,8.22,LEAD,90,surf='lead')
    for i in range(12):window(p,-21.92,1.27,-20.12+i*3.8,2.42,6.2,90)
    for j in (-1,1):
        o=p.sub(0,0,j*41)
        o.box(0,-9,0,85,18,11.32,CHALK,'band')
        o.houseRoof(0,9.,0,86,3.66,12.6,ROOF,style=.42)
        for i in range(18):window(o,-39+4.52*i,4.02,-j*5.68,1.82,3.38,180 if j>0 else 0,2,grille=False)
        for i in range(7):tree(p,i*7-24,j*30,1.23,0,.17)
def churches():
    for name,x,z,a,kind,s in sacred:
        group(name)
        p=base(x,z,a,s)
        if kind=='sophia':sophia_exterior(p)
        elif kind=='eirene':eirene(p)
        elif kind=='apostles':apostles(p)
        elif kind=='pantokrator':pantokrator(p)
        elif kind=='basilica':basilica(p);atrium(p,-35,0,22,28,4.91,3.16)
        elif kind=='octagon':
            p.deck(0,.14,0,44,35,STONE,'pave',4)
            p.box(0,0,0,31,10.5,27,WARM,'band')
            p.houseRoof(0,10.5,0,32,2.3,28,LEAD,surf='lead')
            cupola(p,0,11.66,0,18.3,4.2,6.9,16,WARM)
            for j in [-1,1]:
                for k in range(-3,4):
                    window(p,k*4.25,4.7,j*13.56,2.29,4.47,0 if j>0 else 180,1,trim=WARM)
            apse(p,15,0,0,4.96,11,5)
            colonnade(p.sub(-17.5,0,0,90),7,26.,6.,4.8)
        else:minor(p,variant=1 if kind=='cross' and name.startswith('Gül') else 0)
    group('Parish houses and compounds')
    for x,z,w,d,a,k in fabric['compounds']:
        p=base(x,z,a)
        p.deck(0,.04,0,w,d,0xbeac89,'earth',4)
        for sign in [-1,1]:
            p.box(0,-3.8,sign*d*.5,w+1,6.5,1.,WARM,'band')
            p.box(sign*w*.5,-3.8,0,1.,6.5,d+1,WARM,'band')
            p.box(0,2.7,sign*d*.5,w+1,.41,1.2,ROOF,'clay',lod=1)
            p.box(sign*w*.5,2.7,0,1.2,.41,d+1,ROOF,'clay',lod=1)
        if k:minor(p.sub(3,.08,0,0,min(1,w/40,d/30)),variant=1)
        else:basilica(p.sub(0,.08,0,0,min(1,w/52,d/34)))
        for j in [-1,1]:tree(p,-w*.38,j*d*.32,1.31,0,.16)
if __name__=='__main__':
    churches()
    export()
