"""Open lunettes in the gold shells. All distances are in metres.

Sources used to set the number and disposition are Van Nice, pl. 24, 26,
29, 30, 33 and 36, Paul the Silentiary in Lethaby and Swainson p. 40,
and Mango & Hawkins, pp. 124–136. Aperture dimensions, shell profiles,
stone sections, tessera colours and grille divisions are fitted to this
model. The extent of blocking of the smaller conchs in 1150 is unknown.

In local coordinates +Y leads out of the vault. The azimuth is zero at
the middle opening and increases towards +X. Each radial reveal joins
the cut edges of both shells to an upright stone grille. No floating
decals or backlit patches on the inside.
"""
from mason import *
import mosaic,apse,vault_lead

# (sill above springing, clear jamb, radius, pier screen thickness,
# projected rows, columns). A fifth opening is centred above the altar.
FORM={'Axial':(8.882,1.174,.578,.148,5,4),
      'Apse':apse.REVEAL,
      'Corner':(1.075,1.226,.596,.165,4,4)}

def glasses(p,g,key,r,h,base,thick):
    assert key in FORM
    if 'Foil' not in surfaces:surfaces['Foil']=dict(surfaces['Smalt'],color=[.918,1.34,3.12],rough=1.19,metal=.72)
    isapse=key=='Apse'; large=key=='Axial'
    foot,straight,rw,depth,rows,cols=FORM[key]
    mid=foot+straight
    # The central grille is set high and rather far back on an inclined sill.
    rake=apse.GRILLE_RISE if isapse else 0.
    step=radians(apse.STEP) if isapse else pi/6
    shell=lambda z:R_at(z,r,h)
    yplane=6.851 if isapse else (shell(foot)+R_at(mid+rw,r+thick,h+thick))*.5
    assert yplane+depth*.5<R_at(mid+rw+rake,r+thick,h+thick)+.11,(key,yplane)
    # Thickness available for the marble glazing rebate at the *sill* and
    # *arch*. The exterior edge of the frame may project as a lead eyebrow.
    a=asin(rw/shell(mid))
    assert yplane-depth*.5>shell(foot),(key,yplane,shell(foot))
    N=20
    def numbers(lo,hi,n):return [mix(lo,hi,j/n) for j in range(n+1)]
    def r_step(az):
        # Intersect the three meeting cylinders below the two large shells.
        if not large:return 0.
        k=round(az*3/pi)
        d=14.404 if k else 13.958
        return acos(min(1.,d/(r*cos(az-k*pi/3))))
    # Equal angular cuts at the openings. Include the ends of sectors and
    # cylinder tangencies so both sides of the seam share the same ring.
    anchors=[(i*step-a,i*step+a) for i in range(-2,3)]
    coordinates=[]
    def closed(lo,hi):
        marks=[lo,hi]
        if large:
            for j in (-1,0,1):
                arg=acos((14.404 if j else 13.958)/r)
                for b in [j*pi/3-arg,j*pi/3+arg]:
                    if lo+.00001<b<hi-.00001:marks.append(b)
        marks.sort()
        for l,b in zip(marks,marks[1:]):
            n=max(3,ceil((b-l)*r/(.109 if isapse else .274)))
            coordinates.extend((phi,-1,0.) for phi in numbers(l,b,n)[:-1])
    lo=-pi/2
    for index,(start,stop) in enumerate(anchors):
        closed(lo,start)
        coordinates.extend(((start+stop)*.5-a*cos(pi*j/N),index,pi*j/N) for j in range(N))
        lo=stop
    closed(lo,pi/2)
    coordinates.append((pi/2,-1,0.))
    mat=mosaic.original('Apse','Theotokos') if isapse else 'GoldVault'
    u,v=matfactors(mat)
    # The meridian is an ellipse. Use measured arc length for UVs and
    # for the 4.89 m subject, even beside the nonuniform window cuts.
    t=np.linspace(0.,pi/2,2049)
    L=np.r_[0.,np.cumsum(np.hypot(np.diff(r*np.cos(t)),np.diff(h*np.sin(t))))]
    def length(angle):
        f=min(2047.9999999,angle*4096/pi)
        return float(L[-1]-mix(L[int(f)],L[int(f)+1],f-int(f)))
    centre=apse.CENTRE
    def vertex(phi,theta,outer):
        if outer:
            # Keep rise at the reveals. Above the arch, let the weather
            # side return to a crown one full shell thickness higher.
            theta1=asin((mid+rw)/h)
            shift=rake*min(1.,h*sin(theta)/foot)
            delta=max(0.,(theta-theta1)/(pi/2-theta1))
            theta=asin(min(1.,(h*sin(theta)+shift)/(h+thick))) if theta<=theta1 else mix(asin((mid+rw+rake)/(h+thick)),pi/2,delta)
        c,s=cos(theta),sin(theta)
        R,H=(r+thick,h+thick) if outer else (r,h)
        rho=R*c if theta<pi/2-1e-8 else 0.
        dx,dy=sin(phi),cos(phi)
        pos=(rho*dx,rho*dy,base+s*H)
        normal=unit((-c*dx*H,-c*dy*H,-s*R))
        if outer:return pos,times(normal,-1.)
        d=length(theta)
        tiles=(d*dx/u,d*dy/v)
        if isapse:
            # Concentric courses below the crown (Mango and Hawkins p.125).
            # The horizontal coordinate is distance along each parallel,
            # so the ground keeps its tile pitch all the way to the pole.
            # Slightly closer than the main vault, about 65 courses
            # in the distance covered elsewhere by 64.
            tiles=(rho*phi*1.017/u,d*1.017/v)
            # Project in cross sections normal to the axial meridian. A
            # latitude/longitude projection would pinch the upper halo at
            # the pole and bend the courses of the throne away from vertical.
            across=-r*asin(max(-1.,min(1.,dx*c)))
            through=length(atan2(s,c*dy))
            art,alpha=mosaic.apse_colour(across,through-centre)
            alpha*=mosaic.ramp((pi/2-abs(phi))*rho,.144)
        else:art,alpha=tiles,1.
        return (pos,normal,tiles,art,shade(.959,alpha=alpha))
    foot_t=asin(foot/h)
    mid_t=asin(mid/h)
    def column(phi,crown=0):
        t0=r_step(phi)
        assert t0<foot_t,(t0,foot_t)
        lower=numbers(t0,foot_t,15 if isapse else 28 if large else 8)
        top=asin((mid+rw*crown)/h)
        upper=numbers(top,pi/2,103 if isapse else 35 if large else 21)
        centre=numbers(foot_t,mid_t,14 if isapse else 10)
        return [[(vertex(phi,w,False),vertex(phi,w,True)) for w in part] for part in (lower,centre,upper)]
    roof=vault_lead.chart(base,r+thick,h+thick)
    def slab(a,b,strip):
        for k in range(len(a)-1):
            pole=strip==2 and k==len(a)-2
            row=(a[k],b[k],b[k+1]) if pole else (a[k],b[k],b[k+1],a[k+1])
            if not pole:
                # Use the shorter diagonal round the sharply rising outer
                # ends of the archivolt. Avoid a near-tangent sliver here.
                if dist(row[0][0][0],row[2][0][0])>dist(row[1][0][0],row[3][0][0]):
                    row=row[1:]+row[:1]
            if large and strip==0 and k==0:
                mosaic.quad(p,'BlueSmalt',[q[0] for q in row])
            else:mosaic.quad(p,mat,[q[0] for q in row])
            geom,norm=zip(*(q[1] for q in reversed(row)))
            p.face(vault_lead.SHEET,geom,.857,uv=[roof(*pt) for pt in geom],normal=norm)
    prev=None
    gaps=[[] for _ in anchors]
    for m,(phi,index,f) in enumerate(coordinates):
        cur=column(phi,sin(f))
        if prev:
            last=coordinates[m-1][1]
            for k in (0,1,2):
                if k!=1 or last<0:slab(prev[k],cur[k],k)
            if last>=0:
                if not gaps[last]:gaps[last].append(prev)
                gaps[last].append(cur)
        prev=cur
    # Thin ridges of solder on the weather side, kept out of openings.
    for angle in range(-85,90,10):
        phi=radians(angle)
        if any(l-.012<phi<b+.012 for l,b in anchors):continue
        theta=numbers(r_step(phi),pi*.5-.081,25 if large else 15)
        line=[vertex(phi,t,True)[0] for t in theta]
        for a0,b0 in zip(line,line[1:]):p.rod(vault_lead.SHEET,a0,b0,.029,n=5,c=.856)
    for m,row in enumerate(gaps):
        phi=(m-2)*step
        assert len(row)==N+1
        # The ring starts at the lower-left jamb. Counterclockwise as
        # viewed from the nave. All reveals meet the original edge vertices.
        ring=[]
        for j,edges in enumerate(row):
            ring.append((edges[0][-1],(-rw*cos(pi*j/N),foot)))
        for i,s in enumerate(row[-1][1][1:],1):
            ring.append((s,(rw,asin_height(i,len(row[-1][1])-1,foot_t,mid_t,h))))
        for j in reversed(range(1,N)):
            ring.append((row[j][2][0],(-rw*cos(pi*j/N),mid+rw*sin(pi*j/N))))
        for i,s in reversed(list(enumerate(row[0][1][1:],1))):
            ring.append((s,(-rw,asin_height(i,len(row[0][1])-1,foot_t,mid_t,h))))
        recess(p,g,key,phi,base,yplane,ring,depth)
    p.mesh.flush()

def asin_height(i,count,a,b,h):return sin(mix(a,b,i/count))*h
def R_at(z,r,h):return r*sqrt(1.-(z/h)**2)

def recess(p,g,key,phi,base,yplane,ring,depth):
    foot,straight,rw,depth,rows,cols=FORM[key]
    # Re-express the cut edges in the local coordinates of the transenna.
    cp,sp=cos(phi),sin(phi)
    a=p.sub(0.,0.,base,-degrees(phi))
    def local(t):
        x,y,z=t
        return (cp*x-sp*y,sp*x+cp*y,z-base)
    inner=[local(e[0][0]) for e,v in ring]
    outer=[local(e[1][0]) for e,v in ring]
    rake=apse.GRILLE_RISE if key=='Apse' else 0.
    jamb=[(x,yplane-depth*.5,z+rake) for e,(x,z) in ring]
    rear=[(x,yplane+depth*.5,z+rake) for e,(x,z) in ring]
    # Gold lining, with a coloured border recessed beside the marble.
    # The width of the band is conserved in the deeper parts of the soffit.
    geo=[]
    for k,(i,b) in enumerate(zip(inner,jamb)):
        width=dist(i,b)
        f=min(.88,.27/max(.001,width))
        geo.append(blend(b,i,f))
    n=len(ring)
    for k in range(n):
        j=(k+1)%n
        sill=k<20
        # A counter-clockwise loop in XZ has the usable space on its left.
        # Point both sides of the splayed reveal inwards.
        a.face('GoldVault',[inner[k],inner[j],geo[j],geo[k]],.96)
        if sill:a.face('GoldVault',[geo[k],geo[j],jamb[j],jamb[k]],.937)
        else:a.face('BlueSmalt',[geo[k],geo[j],jamb[j],jamb[k]],.781)
        a.face('Proconnesian',[jamb[k],jamb[j],rear[j],rear[k]],.92)
        a.face('Lead' if sill else 'OldBrick',[rear[k],rear[j],outer[j],outer[k]],.88)
    grille(a,g,foot+rake,straight,rw,yplane,depth,rows,cols)
    if key!='Axial':
        # Width of this linear field follows the circumference of the sill,
        # reveals and crown. The silver foil and blue glass follow the turn.
        diaper(a,geo,jamb,20,key=='Apse')

def grille(p,g,foot,h,r,y,d,rows,cols):
    # Each light is shaped to its own chord and has a reveal on both sides.
    # The screen is a separate non-shadowing mesh, inset behind the bars.
    a=p.sub(0,y,foot)
    # Let the jambs bear into the sill by the depth of its chamfer.
    # Their bevels meet above the flat stone faces on both sides.
    sill=.071
    seat=sill-.008
    for s in (-1,1):
        a.box('Proconnesian',s*(r-.038),0,seat,.078,d,h+.006-seat,.007,c=.908)
    a.arch('Proconnesian',0,0,h,r-.075,d,.077,n=20,c=.951)
    bar=.048 if cols>3 else .061
    inner=r-.071
    for i in range(1,cols):
        x=inner*(2*i/cols-1)
        hi=h+sqrt(max(0.,inner**2-x*x))+.012
        # Only the two outer posts of the apse fall short at their
        # inboard edge. Bed the full chamfer of each end into the arch.
        edge=max(0.,abs(x)-bar*.5)
        crown=h+sqrt((r-.075)**2-edge**2)
        if hi<crown:hi=crown+.006
        a.box('MarbleCut',x,0.,.025,bar,d*.78,hi-.025,.005,c=.952)
    # Return the bevel into the splayed reveal at each end.
    a.box('MarbleCut',0.,0.,0.,2*(r+.009),d,sill,.008,c=.874)
    for i in range(1,rows+1):
        a.box('MarbleCut',0.,.001,h*i/rows-bar*.5,inner*2.,d*.83,bar,.004,c=.942)
    for i in (1,2):
        rise=inner*i/3.
        # Size the chord at the widest edge and centre its lesser
        # thickness so the posts stand proud on both sides.
        low=rise-bar*.5
        a.box('Proconnesian',0.,0.,h+low,2*sqrt(inner**2-low**2),d*.74,bar,.004,c=.927)
    diffuser=a.sub(0,d*.5+.004,mesh=g)
    anchor=(0.,0.,h*.53)
    outline=[(-r,0.,0.),(r,0.,0.)]+[(r*cos(j*pi/20),0.,h+r*sin(j*pi/20)) for j in range(21)]
    for i,b in enumerate(outline):
        diffuser.face('HighGlass',[anchor,outline[i-1],b],c=[shade(.895),shade(.568),shade(.568)])

def diaper(p,geo,marble,start,silver):
    # Chord by chord tessera coordinates on the actual reveal. The only
    # additional surface is a 1.6 mm inlay on the *inside* of the masonry.
    A=geo[start:]+geo[:1]
    B=marble[start:]+marble[:1]
    mid=[blend(a,b,.5) for a,b in zip(A,B)]
    run=[0.]
    for u,v in zip(mid,mid[1:]):run.append(run[-1]+dist(u,v))
    from bisect import bisect
    def pt(s,t):
        i=max(0,min(len(mid)-2,bisect(run,s)-1))
        f=(s-run[i])/(run[i+1]-run[i])
        a=blend(A[i],A[i+1],f)
        b=blend(B[i],B[i+1],f)
        n=unit(cross(minus(mid[i+1],mid[i]),minus(b,a)))
        return plus(blend(a,b,t),times(n,.0016))
    nx=max(10,2*round(run[-1]/.512))
    step=run[-1]/nx
    # Draw one diamond or a Greek saltire per repeat. Trim every motif
    # to the individual chord so the gold never floats across an arris.
    def band(mat,x0,x1,lo0,lo1,hi0,hi1):
        for i in range(len(A)-1):
            start=max(x0,run[i]);stop=min(x1,run[i+1])
            if start+.00001>=stop:continue
            def at(x):return (x-x0)/(x1-x0)
            def edge(x,low,high):return pt(x,mix(low,high,at(x)))
            u,v=edge(start,lo0,lo1),edge(stop,lo0,lo1)
            a,b=edge(stop,hi0,hi1),edge(start,hi0,hi1)
            if dist(u,b)<.00001:p.face(mat,[u,v,a])
            elif dist(a,v)<.00001:p.face(mat,[u,v,b])
            else:p.face(mat,[u,v,a,b])
    band('Foil',0,run[-1],0.,0.,.051,.051)
    band('Foil',0,run[-1],.95,.95,1.,1.)
    for i in range(nx):
        t=i*step;v=t+step
        if i%2:
            # Slender white arms, joined at one central tessera.
            m='Foil' if silver else 'Smalt'
            for j in (-1,1):
                for q in (-1,1):
                    h,f=(t+.08*step,t+.5*step) if q<0 else (t+.5*step,t+.92*step)
                    y0,y1=(.5+j*.336,.5+j*.05) if q<0 else (.5+j*.05,.5+j*.336)
                    band(m,h,f,y0-.05,y1-.05,y0+.05,y1+.05)
        else:
            for j in (-1,1):
                h,k=(t+.036*step,t+.5*step) if j<0 else (t+.5*step,v-.036*step)
                lo0,lo1=(.49,.078) if j<0 else (.078,.49)
                band('Smalt',h,k,lo0,lo1,min(.5,lo0+.119),min(.5,lo1+.119))
                band('Smalt',h,k,max(.5,.881-lo0),max(.5,.881-lo1),1.-lo0,1.-lo1)
                h,k=(t+.191*step,t+.5*step) if j<0 else (t+.5*step,v-.191*step)
                lo0,lo1=(.499,.241) if j<0 else (.241,.499)
                band('RedSmalt' if i%4 else 'GreenSmalt',h,k,lo0,lo1,1-lo0,1-lo1)
