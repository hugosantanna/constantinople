
"""Hagia Sophia exterior, following Van Nice plates 1–8 and 27.
Local +Y faces the observer. All stone, lead and brick are original geometry.
For uncertainty of dating, finish and reconstruction see the site register.
"""
from mason import *
def ringwork(p,x,y,z,r,h,deep=.183,t=.413,stone='RedBrick',inner=False):
    """Laid bricks follow a relieving arch. Thin, splayed, flush mortar beds."""
    a=p.sub(x,y,z)
    a.arch('Mortar',0,-.023,0,r-.031,deep,t+.073,n=36,rise=h-.028)
    n=round(pi*(r+h+t)*.5/.109)
    delta=pi/n
    for j in range(n):
        alpha=delta*(j+.5)
        ht=t+p.rng.uniform(-.019,.03)
        angle=delta*p.rng.uniform(.438,.722)
        bevel=.008+p.rng.uniform(-.006,.007)
        def pt(da,b):return ((r+b)*cos(alpha+da),(h+b)*sin(alpha+da))
        a.profile('ArchBrick',[pt(-.5*angle,0),pt(.5*angle,0),pt(.47*angle,ht),pt(-.47*angle,ht)],
                  bevel,deep,p.rng.uniform(.7,1.)*(.93 if stone=='PaleBrick' else .778))
    if not inner:
        a.arch('FiredPatch',0,.005,0,r+t+.052,deep+.061,.062,n=38,rise=h+t+.048,c=.91)
def repair(p,x,y,z,w,h,kind='LimePatch',thick=.031):
    """A solid patch with a broken face, undercut edge and darker bedding.
    Sample an irregular contour at physical scale. Splits are angled and a
    few losses follow individual brick beds. Keep the finish opaque.
    """
    if min(w,h)<.044:return
    rng=random.Random(seedfor(f'flint/{p.mesh.name}/{p.x+x:.4f}/{p.y+y:.4f}/{p.z+z:.4f}/{w:.4f}/{h:.4f}'))
    a=p.sub(x,y,z)
    grain=[rng.random()*tau for k in range(9)]
    count=min(182,max(27,round((w+h)*2/.055)))
    # A simple star polygon stays triangulable even at the narrowest waists.
    radii=[]
    for j in range(count):
        t=tau*j/count
        v=sum(c*sin(freq*t+b) for c,freq,b in zip(
            (.079,.069,.075,.047,.036,.022), (2,3,5,7,11,17),grain))
        df=(1.-abs(cos(t))**6)
        v+=.115*df*sin(4*t+grain[8])
        d=rng.uniform(-.037,.038)
        if rng.random()<.086:d-=rng.uniform(.027,.105)
        radii.append(min(1.,max(.482,.805+v+d)))
    layer=max(.009,thick)
    colour=rng.uniform(.69,.896)
    # Section the worn edge down to a grey-brown substrate. All layers
    # are part of a single sealed solid, with no duplicate flat decals.
    outer=[];rim=[];face=[];inside=[]
    for j,v in enumerate(radii):
        t=tau*j/count
        x0=.495*w*cos(t)*v;h0=.495*h*sin(t)*v
        wz=min(w,h)*.206
        retreat=min(.118,.0038/max(.019,hypot(x0,h0)))*rng.uniform(.52,1.58)
        q=rng.uniform(.54,1.17)
        outer.append((x0,-max(.023,layer*.92),.5*h+h0))
        rim.append((x0,.53*layer*q,.5*h+h0))
        face.append(((1-retreat)*x0,layer*(.863+.081*q),.5*h+(1-retreat)*h0))
        inside.append((.757*x0,layer*(.987+.061*q),.5*h+.757*h0))
    # Positive t runs anticlockwise in X,Z, so reverse the outer cap.
    center=(0,layer*1.097,.5*h)
    base=(0,-max(.023,layer*.92),.5*h)
    for j in range(count):
        i=j-1
        a.face('Mortar',[base,outer[i],outer[j]],.462)
        a.face('Mortar',[outer[i],rim[i],rim[j],outer[j]],shade(.448+.05*sin(j*.227),.051))
        a.face(kind,[rim[i],face[i],face[j],rim[j]],shade(colour*.811,.044))
        a.face(kind,[face[i],inside[i],inside[j],face[j]],
               [shade(colour*.914),shade(colour),shade(colour),shade(colour*.914)])
        a.face(kind,[center,inside[j],inside[i]],colour)

def fabric(p,w,y,bottom,top,seed,fill=.51):
    """The remnant edges sit under the upper lip and along sill or plinth
    returns. Keep exposed strips below the run-off from the coping.
    """
    height=top-bottom
    if w<.39 or height<.39:return
    rng=random.Random(seedfor(f'render/{seed}/{p.x:.2f}/{p.y:.2f}/{w:.3f}'))
    # One wet streak under a joint for each ~2 m length. Allow some bays
    # to have weathered away completely and others to retain broad islands.
    spans=max(1,round(w/rng.uniform(1.49,2.53)))
    step=w/spans
    for j in range(spans):
        f=(j+.5)*step-.5*w
        if rng.random()<.112:continue
        side=rng.choice([-1.,1.])
        channel=side*rng.uniform(.205,.312)*step
        top_edge=top-rng.uniform(.001,.052)
        sill_edge=bottom+rng.uniform(.015,.117)
        breadth=step*rng.uniform(.507,.812)
        deep=min(height*.45,breadth*rng.uniform(.58,1.41))
        stain=rng.choice(['LimePatch','LimeChips','LimeChips'])
        mode=rng.random()
        if mode<min(.94,fill+.35):
            x=f-.111*side*step
            h=deep*rng.uniform(.61,1.11)
            repair(p,x,y,top_edge-h*.911,breadth,h,stain,.021)
            if height>1.36:
                # One broken shoulder at the limit of the surviving skin.
                repair(p,x+channel*.116,y,top_edge-h*.885-rng.uniform(.143,.274),
                       .183*breadth,min(.271,h*.39),'LimePatch',.0145)
            if height>1.86 and step>1.04:
                # Short mineral tracks at the exposed bed, behind the lip.
                runoff(p,f+channel,y+.003,top_edge,min(.53,deep*.88),.011)
        if height<.9 or mode<=.19:continue
        if j in (0,spans-1) and height>1.91 and rng.random()<.48:
            # Broken side return, interrupted near the foot of the wall.
            width=min(.391,step*.29)
            x=f+(-1 if j==0 else 1)*(.50*step-.451*width)
            high=min(height*.522,rng.uniform(.72,2.13))
            repair(p,x,y,bottom+.232,width,high,'LimePatch',.019)
        width=step*rng.uniform(.242,.633)
        h=min(.311*height,rng.uniform(.193,.807))
        x=f+rng.uniform(-.14,.14)*step
        repair(p,x,y,sill_edge-.098*h,width,h,'LimeChips',.022)
        if h>.312:
            u=f+.38*step*side
            repair(p,u,y,sill_edge+.013,.127*step,.407*h,'Mortar',.014)
def ledge(p,w,y,z,d=.248,h=.21,stone='Limestone'):
    n=max(1,round(w/1.76))
    for j in range(n):
        p.box(stone,(j+.5-n*.5)*w/n,y,z,w/n-.007,d,h,.016,c=p.rng.uniform(.764,.992),chip=.857,offset=True)
def ashlar(p,w,y,z,rows,ht=.468,d=.221,mode=0):
    """Foundation courses. Staggered stone blocks with edge damage."""
    rng=p.rng
    for j in range(rows):
        at=-.5*w
        while at<w*.5-.031:
            width=min(.5*w-at,rng.uniform(.709,1.29) if j%2==0 or at>-.49*w else rng.uniform(.414,.766))
            if w*.5-at-width<.36:width=.5*w-at
            x=at+.5*width
            kind=rng.choices(['Chalk','Umber','Limestone','BlueGrey','Bedrock'],[1,1,11,1,6] if mode else [1,2,6,1,13])[0]
            p.box(kind,x,y+rng.uniform(-.011,.009),z+ht*j,width-.012,d,ht-.011,.016,c=rng.uniform(.661,.9),offset=True,chip=1.09)
            at+=width
def runoff(p,x,y,z,h,d=.029):
    for j in range(4):
        a=x+p.rng.uniform(-.105,.105)
        w=p.rng.uniform(.016,.056);l=h*p.rng.uniform(.36,1.)
        p.profile('Mortar',[(a-w,z),(a+w,z),(a+.012,z-l*.41),(a+.006,z-l),(a-.016,z-.69*l)],y,d,.463+j*.047)
def chute(p,x,y,z,k=1.,heel=.103):
    a=p.sub(x,y,z,0,k)
    a.beam('Bedrock',(0,-.29,.021),(0,.86,-.143),.382,.107,c=.757)
    for s in (-1,1):
        a.beam('Bedrock',(s*.171,-.29,heel),(s*.171,.872,-.059),.073,.199,c=.823)
    a.beam('Lead',(0,-.19,.076),(0,.881,-.09),.291,.026,c=.688)
    a.box('Bedrock',0,.107,-.347,.379,.553,.244,.021,c=.711,chip=.934)
    a.box('Bedrock',0,.079,-.532,.287,.381,.231,.022,c=.779,chip=.827)
    runoff(a,0,-.184,-.486,2.168,.051)
def pierced_bar(p,material,x,z,length,bar,upright=True,front=.041,tone=.89):
    """Salzenberg's reveal opens towards the interior of the church."""
    outer=bar*.5
    inner=max(.013,outer-.014)
    start=((0,1),(1,0)) if upright else ((1,0),(0,-1))
    axis,side=start
    def vertex(t,d,y):return (x+axis[0]*t+side[0]*d,y,z+axis[1]*t+side[1]*d)
    loop=[(-outer,front),(outer,front),(inner,front-.078),(-inner,front-.078)]
    # Local depth x section faces (+Y, +side, -Y, -side).
    for i,shade in enumerate((tone,tone*.93,tone,tone*.91)):
        a,b=loop[i],loop[(i+1)%4]
        p.face(material,[vertex(0,*a),vertex(length,*a),vertex(length,*b),vertex(0,*b)],shade)
def carved_cross(p,x,y,z,r,stone='MarbleCut'):
    # A roundel and a shallow cross with slightly flared arms.
    p.arch(stone,x,y,z,.795*r,.041,.132*r,n=14,c=.94)
    p.arch(stone,x,y,z,.795*r,.041,.132*r,n=14,c=.94,start=180)
    for j in range(4):
        a=j*pi*.5
        pts=[(x+(u*cos(a)-v*sin(a))*r,z+(u*sin(a)+v*cos(a))*r) for u,v in ((-.129,.067),(-.113,.334),(-.191,.729),(.191,.729),(.113,.334),(.129,.067))]
        p.profile(stone,pts,y+.001,.048,.907)
    p.box(stone,x,y,z-.141*r,.29*r,.048,.282*r,c=.95)
def fret(p,x,y,z,length):
    # Small square turns on accessible faces only, following the meander
    # described on the older western window screens.
    count=max(1,round(length/.117)); inc=length/count
    for j in range(count):
        path=[(-.034,0),(-.034,.79),(.012,.79),(.012,.51),(-.008,.51),(-.008,.25),(.034,.25),(.034,1.)]
        for a,b in zip(path,path[1:]):
            p.box('MarbleCut',x+.5*(a[0]+b[0]),y,z+inc*(j+min(a[1],b[1]))-.005,
                    .011+abs(a[0]-b[0]),.012,.011+inc*abs(a[1]-b[1]),c=.723)
def glasslight(p,x,z,dx,dh,odds):
    if p.rng.random()>odds:return
    # A portion of the pierced cells carry opaque, clouded pieces. Leave
    # clear cells optically open for direct illumination and through views.
    y=.002
    p.face('CloudPane' if p.rng.random()<.658 else 'OldPane',
           [(x,y,z),(x,y,z+dh),(x+dx,y,z+dh),(x+dx,y,z)],p.rng.uniform(.61,1.))
def lattice_head(p,r,hr,n,colour,odds):
    """Arc-clipped rectangular lattice, the mortar joint hides its ends."""
    if min(hr,r)<.113:return
    rows=max(1,round(hr/.286))
    col=max(1,round(2*r/.293/n))*n
    dx=2*r/col;dz=hr/rows
    def height(x):return hr*sqrt(max(0,1-(x/r)**2))
    for j in range(1,col):
        x=(j-.5*col)*dx
        jnt=j%(col//n)==0
        # Measure to the highest corner of the cut. Stopping at
        # the centreline leaves the hollow bar open on the steep
        # part of the arch. The arch hides the surplus at the other edge.
        width=.135 if jnt else .084
        h=height(max(0.,abs(x)-width*.5))
        if jnt:p.box(colour,x,.008,.0,width,.198,h+.031,c=.83)
        else:pierced_bar(p,colour,x,0,h+.019,width)
    for i in range(1,rows):
        z=hr*i/rows
        width=.082
        length=r*sqrt(max(0,1-((z-width*.5)/hr)**2))+.016
        pierced_bar(p,colour,-length,z,2*length,width,False,.044)
    for j in range(col):
        x=(j-col*.5)*dx
        h=min(height(x),height(x+dx))
        for i in range(int(h/dz)):glasslight(p,x,dz*i,dx,dz,odds)
def transenna(p,w,h,rise,lights=3,crown=True,colour='MarbleCut'):
    """Stone windows. Main posts, a breast wall, pierced lower closures,
    transverse architrave and quarter-foot marble grilles. See the register.
    """
    r=w*.5
    if crown:
        for s in [-1,1]:
            p.box(colour,s*(r-.104),0,.002,.245,.479,h+.108,.019,c=.899)
        # Carry the hidden outer edge into the brick reveal. The old
        # 155 mm ring left a slit near the springing of the ellipse.
        p.arch(colour,0,0,h,r-.137,.41,.218,n=32,rise=rise-.119,c=.91)
    pitch=(2*r-.26)/lights
    base=-pitch*.5*lights
    low=p.z<2.12
    tall=h>3.584
    breast=min(.476 if low else (.776 if p.z>12.9 else .364),.159*h) if tall else .132
    p.box('Limestone',0,0,h-.098,2*r-.13,.355,.16,.018,c=.829)
    p.box('MarbleCut',0,0,h+.019,2*r-.124,.424,.074,.013,c=.864)
    mid=breast+(h-.134-breast)*(.363 if tall else .427)
    if tall:p.box('Proconnesian',0,0,mid-.094,2*r-.125,.351,.182,.012,c=.923)
    for i in range(lights):
        a=p.sub(base+pitch*(i+.5),0)
        if i:
            x=-.5*pitch
            a.box('Proconnesian',x,0,.017,.189,.427,h-.034,.017)
            a.box(colour,x,0,h-.207,.311,.524,.25,.016,c=.897)
            a.box(colour,x,0,.023,.266,.527,.29,.026,c=.928)
            if low:
                fret(a,x,.215,.402,1.161)
        a.box('Proconnesian',0,0,.006,pitch-.103,.127,breast-.006,.011,c=.793,offset=True)
        if tall:
            a.box(colour,0,0,breast-.079,pitch,.268,.114,.014,c=.93)
            if low or h>5.986:
                carved_cross(a,0,.072,breast*.433,breast*.367)
                for s in (-1,1):
                    a.box(colour,s*(pitch*.5-.184),.06,.052,.051,.045,breast-.153,.004,c=.863)
        zones=[(breast,mid-.072,True),(mid+.069,h-.072,False)] if tall else [(breast,h-.069,False)]
        density=p.rng.uniform(.118,.366)
        for z0,top,massive in zones:
            cols=max(2,round((pitch-.143)/(.397 if massive else .292)))
            rows=max(2,round((top-z0)/(.393 if massive else .284)))
            dx=(pitch-.139)/cols;dz=(top-z0)/rows
            for j in range(1,cols):
                x=(j-cols*.5)*dx
                pierced_bar(a,colour,x,z0,top-z0,.112 if massive else .085)
            for j in range(1,rows):
                pierced_bar(a,colour,-dx*cols*.5,z0+dz*j,cols*dx,.108 if massive else .085,False,.043,.84)
            for j in range(cols):
                for k in range(rows):
                    glasslight(a,(j-.5*cols)*dx,z0+k*dz,dx,dz,density+(.116 if massive else 0.))
    lattice_head(p.sub(z=h),r-.123,rise-.108,lights,colour,.193)
def large_light(p,w,depth,lo,spring,rise,top,lights=3,m='OldBrick',inner='GoldVault',walls=True):
    r=.5*w;d=.5*depth;h=spring-lo
    if walls:p.spandrel(m,0,0,spring,r,depth,top,n=32,rise=rise)
    for s in (-1,1):p.box('Proconnesian',s*(r-.043),-.083,lo-.01,.141,depth-.032,h+.024,.013,c=.917)
    p.box('Proconnesian',0,0,lo-.199,w+.349,depth+.319,.221,.019,c=.909)
    p.box('Bedrock',0,d+.061,lo-.287,w+.372,.424,.106,.011,c=.861)
    # Lap the inner lining, brick bed and outer mortar at the impost.
    # Keep the same heads without three finishes sharing a bottom face.
    p.arch('FiredPatch',0,-.061,spring+.009,r-.011,depth-.059,.169,n=30,rise=rise-.038)
    p.arch(inner,0,-d,spring-.006,r-.046,.188,.168,n=30,rise=rise-.041)
    ringwork(p,0,d-.014,spring,r-.007,rise,.17,min(.456,.184+.081*r),m)
    transenna(p.sub(0,.039,lo),w-.137,h,rise-.063,lights)
def register_glass():
    from finishes import clone
    clone('ArchBrick','Mortar',[1.063,.692,.521],weathered=True)
    finish('CloudPane',0x687166,.53,.108,both=True)
    finish('OldPane',0x878770,.59,.063,both=True)

def folded(p,x0,x1,y0,y1,height,bed,*,pitch=.841,step=1.013,wall='OldBrick',depth=.072,returns=True,curve=None,joint=None):
    """Rolled sheet panels over a bedding. The standing seams follow the fall.
    Sample a height function in metres, with a closed fascia at the boundary.
    """
    nx=max(1,round((x1-x0)/pitch));ny=max(2,round((y1-y0)/step))
    xs=np.linspace(x0,x1,nx+1).tolist();ys=np.linspace(y0,y1,ny+1).tolist()
    def vertex(x,y):
        if curve:x,y=curve(x,y)
        return (x,y,height(x,y))
    pts=[[vertex(x,y) for y in ys] for x in xs]
    for i in range(nx):
        c=p.rng.uniform(.785,.988)
        for j in range(ny):
            a,b,e,d=pts[i][j],pts[i+1][j],pts[i+1][j+1],pts[i][j+1]
            p.face('Lead',[a,b,e,d],c=c*p.rng.uniform(.961,1.01),uv=[(x/.911,y/1.857) for x,y,z in (a,b,e,d)])
            if j%3==1:p.beam('Lead',a,b,.049,.033,c=.688)
            p.beam('Lead',a,d,.057,.081,c=.717)
            if i==nx-1:p.beam('Lead',b,e,.061,.094,c=.74)
    if not returns:return
    def rim(a,b):
        if joint and joint(a,b):return
        x,y,z=a;u,v,h=b
        p.face(wall,[(x,y,bed),(u,v,bed),(u,v,h-.011),(x,y,z-.011)],c=.872)
        if curve:
            # Return the edge to the wall core. The apron projects over
            # the gallery and the space under the lip is visible from below.
            k=.448/hypot(u-x,v-y)
            dx,dy=k*(y-v),k*(u-x)
            p.face(wall,[(x,y,bed),(x+dx,y+dy,bed),(u+dx,v+dy,bed),(u,v,bed)],c=.741)
        p.beam('Lead',a,b,.189,depth*2.,c=.797)
    for i in range(nx):
        rim(pts[i][0],pts[i+1][0]);rim(pts[i+1][-1],pts[i][-1])
    for j in range(ny):
        rim(pts[0][j+1],pts[0][j]);rim(pts[-1][j],pts[-1][j+1])
WEST_PIERS=(-10.71,-3.581,3.588,10.697)

def west_bays(limit,half):
    left=-limit
    for x in WEST_PIERS:
        yield left,x-half
        left=x+half
    yield left,limit

def west_lead(p):
    # Outer porch. Local Y points west. A low common ridge above the groins
    # falls to a lower eave over the foreground openings.
    p.box('PaleBrick',0,-3.234,8.373,71.49,8.027,.441)
    def surface(x,y):
        # Seat the high return below the narthex sills, including its
        # standing seams. The low eaves still fall to the court scuppers.
        saddle=.061*sin(pi*(x+3.48)/6.977)**2
        return 9.057-.048*y+saddle*min(1.,max(0.,-y)*.233)+.021*sin(1.36*x)*cos(.653*y)
    # End the fascia at the outer piers. The shorter sheets between
    # each pair of supports have turned-up edges instead of free eaves.
    for lo,hi in west_bays(35.786,.975):
        folded(p,lo,hi,-6.93,.923,surface,8.697,step=.792)
        ledge(p.sub((lo+hi)/2,0),hi-lo,.772,8.572,.508,.242)
    for x in WEST_PIERS:
        folded(p,x-.975,x+.975,-5.61,-.003,surface,8.697,step=.792,returns=False)
        for y,z,w in ((.047,9.184,2.074),(-5.66,9.619,1.93)):
            p.box('Lead',x,y,z-.432,w,.158,.44,.012,c=.735)
        for side in (-1,1):
            p.box('Lead',x+side*.986,.543,8.856,.112,1.122,.336,.012,c=.78)
            p.box('Lead',x+side*.935,-6.195,9.178,.158,1.245,.444,.012,c=.78)
    for x in (-31.091,-17.745,-12.33,12.33,17.55,31.201):chute(p,x,.966,8.919,.837)
def west_fliers(p,q):
    # Four arches reach between the close central abutments and the
    # western gallery. Their dating is disputed. Retain the type conjecturally.
    for index,x in enumerate(WEST_PIERS):
        a=p.sub(x,1.031)
        q.box('Collision',x,1.107,-.317,2.143,2.491,10.023)
        a.box('LeadStone',0,.112,-.35,2.039,2.229,9.827,.023,c=.844)
        a.box('Bedrock',0,.126,-.371,2.201,2.414,1.051,.024,c=.829,chip=.981)
        a.box('Proconnesian',0,.162,.639,2.215,2.483,.273,.016,c=.881)
        ashlar(a,2.091,1.202,.899,9,.451,.211,1)
        for s in (-1,1):ashlar(a.sub(.998*s,.086,0,-90*s),2.238,0,.891,9,.451,.154)
        a.box('Limestone',0,.135,4.972,2.174,2.419,.284,.026,c=.822)
        a.box('PaleBrick',0,.16,5.227,1.952,2.431,4.171,.031,c=.881)
        fabric(a,1.907,1.379,5.346,9.011,index+55,.84)
        a.box('Limestone',0,.189,9.184,2.137,2.626,.337,.023,c=.915)
        # Shrinking support, arch intrados rises from porch cornice.
        a.box('OldBrick',0,.107,9.433,1.883,2.192,4.341,.041,c=.862)
        a.box('Limestone',0,.098,13.691,2.012,2.34,.286,.029,c=.83)
        a.box('PaleBrick',0,.071,13.911,1.691,1.974,1.814,.024,c=.96)
        fabric(a,1.636,1.197,9.524,13.347,index,.61)
        # The spring line clears the high side of the porch. Leave a
        # straight length of brick between the curve and the gallery sill.
        along=a.sub(0,-3.8,0,90)
        along.spandrel('PaleBrick',0,0,10.324,2.86,1.656,15.676,n=37,rise=3.831)
        a.box('OldBrick',0,-7.297,8.72,1.862,1.338,1.435,c=.862)
        a.box('Limestone',0,-7.294,10.133,1.992,1.433,.191,.018,c=.83)
        a.box('Limestone',0,.107,10.133,2.012,2.34,.191,.018,c=.83)
        a.box('OldBrick',0,-7.289,10.31,1.694,1.285,3.143,c=.862)
        a.box('Proconnesian',0,-7.396,13.437,1.934,1.094,.269,.018,c=.83)
        a.box('PaleBrick',0,-7.193,13.704,1.653,1.094,2.027,c=.96)
        a.box('PaleBrick',0,-7.691,13.704,1.219,.602,2.561,c=.96)
        for side in (-1,1):
            strip=along.sub(0,.835*side,0,0 if side>0 else 180)
            ringwork(strip,0,0,10.324,2.859,3.819,.132,.564,'OldBrick')
        # Seat the coping in the gallery masonry and turn the lead up
        # against the pier. The outward fall drains towards the court.
        a.box('Bedrock',0,-3.223,15.603,1.766,8.668,.294,.026,c=.874)
        folded(a,-.944,.944,-7.492,1.171,lambda u,v:16.216-.29*abs(u)-.012*v,15.874,pitch=.472,step=1.39)
        a.box('Lead',0,-7.438,15.948,1.954,.156,.454,.014,c=.836)
        for j in range(3):
            a.box('Iron',0,1.384,5.75+1.394*j,.14,.072,.128,.014,c=.855)
            if j==1:runoff(a,.024,1.395,7.123,1.91)
        a.mesh.flush()
def west_crown(p):
    # West gallery barrel roof next to the stair turrets. The crown lies well
    # below the high lunette. Narrower edge rolls cover the lunette sill.
    def surface(x,y):
        return 23.574+.969*max(0.,1.-abs((y+4.95)/6.04)**1.74)-.033*y+.019*sin(.831*x+.42)
    folded(p,-35.978,35.978,-10.816,1.148,surface,23.207)
    ledge(p,71.793,.821,23.014,.404,.281)
    for u in (-30.42,-17.531,-3.527,3.572,17.443,30.682):chute(p,u,1.093,23.472,.916)
    for side in (-1,1):
        a=p.sub(9.603*side,-11.931)
        a.box('OldBrick',0,-.354,23.411,4.026,5.634,4.833,.039,c=.869)
        a.box('Limestone',0,-.338,28.034,4.262,5.842,.263,.023,c=.854)
        folded(a,-2.169,2.169,-3.304,2.628,lambda x,y:28.697-.174*abs(x),28.217)
        b=a.sub(0,.446)
        b.drum('PaleBrick',0,0,27.187,1.64,5.521,36,c=.845)
        b.drum('Limestone',0,0,32.577,1.737,.26,36,c=.835)
        for j in range(3):
            # The inward sector is occupied by the west lunette. Place
            # that stair slit on the free face toward the main dome.
            azimuth=180. if j-1==side else (j-1)*77.
            c=b.sub(a=azimuth).sub(y=1.608)
            z=29.382+.318*((j+side)%3)
            # Cut the backing to the curve so its corners cannot show
            # through the round head above either jamb.
            edge=[(-.173,z),(.173,z)]+[(.173*cos(pi*i/16),z+.66+.156*sin(pi*i/16))
                                      for i in range(17)]
            c.profile('Dark',edge,0,.077)
            c.box('Cream',0,.037,z-.159,.506,.187,.181,.012,c=.871)
            ringwork(c,0,.054,z+.66,.188,.169,.096,.166,'OldBrick',True)
        profile=[(.955*sin(pi*t/20),1.786*cos(pi*t/20)+.037) for t in range(11)]
        b.lathe('Lead',0,0,32.796,profile,n=30,c=.817)
        for k in range(15):
            for (z,r),(h,s) in zip(profile,profile[1:]):
                b.rod('Lead',circle(0,0,r+.01,k*tau/15,32.82+z),circle(0,0,s+.01,k*tau/15,32.82+h),.036,n=5)
        b.drum('Lead',0,0,33.694,.304,.214,n=16,c=.731)
def west_lights(p,centres):
    p.box('PaleBrick',0,-4.945,12.373,71.688,11.287,1.059)
    p.box('Proconnesian',0,-4.942,13.391,71.597,11.213,.163)
    p.box('OldBrick',0,0,13.409,71.704,1.625,.677)
    for lo,hi in west_bays(35.865,.966):
        ledge(p.sub((lo+hi)/2,0),hi-lo,.787,13.437,.308,.269,'Proconnesian')
    p.box('LimePatch',0,-4.803,22.971,71.735,11.407,.296)
    gaps=[-35.847]
    for i,x in enumerate(centres):
        w=(5.552,5.227,5.439,5.632,5.91)[4-abs(i-4)]
        a=p.sub(x,0)
        ht=(20.452,20.208,20.391,20.202,20.246)[4-abs(i-4)]
        rise=2.237 if i!=4 else 2.497
        large_light(a,w,1.624,14.041,ht,rise,23.181,4 if i in (3,4,5) else 3,'PaleBrick')
        gaps.extend([x-w*.5,x+w*.5])
        if i%3==0:p.mesh.flush()
    gaps.append(35.847)
    for i,(x0,x1) in enumerate(zip(gaps[::2],gaps[1::2])):
        a=p.sub(.5*(x0+x1),0)
        a.box('PaleBrick',0,0,14.061,x1-x0+.016,1.622,9.142)
        if i not in (0,9):fabric(a,x1-x0,.811,14.13,22.552,i+332,.661)
        else:
            sign=1 if i==9 else -1
            width=x1-x0
            # Wetting at the parapet and small accumulations in the inner
            # corner. Keep the middle courses exposed to the west wind.
            for u,z,l,h,mat,d in [
                (.091,20.83,.436,2.157,'LimePatch',.023),
                (.027,20.632,.121,.521,'LimeChips',.017),
                (.249,21.572,.193,1.552,'LimeChips',.018),
                (-.416,21.767,.14,1.204,'Mortar',.021),
                (-.46,14.154,.08,1.086,'LimeChips',.016),
                (.271,14.117,.128,2.361,'LimePatch',.022),
                (.128,14.099,.213,.86,'LimeChips',.017),
                (.149,15.026,.037,.342,'Mortar',.011),
                (.287,16.506,.057,.283,'LimePatch',.018)]:
                repair(a,sign*width*u,.811,z,width*l,h,mat,d)
            runoff(a,-.19*sign*width,.818,22.81,1.577,.019)
            runoff(a,.317*sign*width,.818,18.199,.928,.011)
        if i in (0,9):
            a.box('OldBrick',(-1 if i==0 else 1)*(x1-x0)*.419,.272,13.281,.911,1.561,9.888,.027)
    for s in (-1,1):
        a=p.sub(s*35.164,-4.944,0,-90*s)
        a.box('OldBrick',0,0,13.298,11.292,1.397,1.941)
        large_light(a,5.863,1.402,15.173,19.591,2.158,23.197,3,'OldBrick')
        for u in (-1,1):
            b=a.sub(4.288*u,0)
            b.box('PaleBrick',0,0,15.233,2.746,1.397,7.938)
            fabric(b,2.557,.701,15.465,22.84,10*s+u)
    west_crown(p)

def light_strip(p,w,style=0,centre=False):
    """Gallery end walls with a narrow, stepped pair or a high triplet."""
    if centre:
        span=w*.718;lights=3
        z=13.978
        # Spring just over the gallery order. The outer band of brick
        # above the arch must fit below the eave as well as the vault.
        rise=3.141;spring=19.225;top=23.661
    else:
        span=w*.741
        z=14.111
        rise=2.36;spring=19.36;top=22.987
        lights=2 if style%3==0 else 3
    p.box('OldBrick',0,0,12.768,w+.008,1.114,z-12.753)
    ledge(p,w,.556,13.271,.257,.193)
    large_light(p,span,1.122,z,spring,rise,top,lights,'OldBrick' if style%2 else 'PaleBrick')
    for s in [-1,1]:
        x=s*(w+span)*.25
        p.box('PaleBrick',x,0,z-.013,(w-span)*.5+.017,1.111,top-z+.028)
        fabric(p.sub(x,0),(w-span)*.5,.556,z+.21,spring-.37,round(p.x)+style+s,.245)
    ledge(p,w,.514,top-.309,.274,.173,'Bedrock')
def small_strip(p,w,seed=0):
    """Three sets of openings of different heights under one relieving arch."""
    spring=19.911; arch=w*.436
    shape=[-.284,0,.284] if w>8.35 else [-.213,.213]
    p.box('PaleBrick',0,0,12.716,w+.009,1.121,1.282)
    ends=[-.5*w]
    for i,r in enumerate(shape):
        x=w*r; span=min(2.182,w*.228 if len(shape)>2 else w*.311)
        lo=13.962
        top=20.213 if r else 21.128
        b=p.sub(x)
        large_light(b,span,1.119,lo,16.971,.852,18.422,1,'OldBrick')
        b.box('OldBrick',0,0,18.407,span,1.118,.51)
        large_light(b,span,1.119,18.881,top,.783,22.993,1,'PaleBrick')
        ends.extend([x-span*.5,x+span*.5])
    ends.append(w*.5)
    for a,b in zip(ends[::2],ends[1::2]):
        q=p.sub((a+b)*.5)
        q.box('OldBrick',0,0,13.986,b-a+.012,1.113,9.047)
        fabric(q,b-a,.558,14.12,20.,round(q.x)+seed,.163)
    ringwork(p,0,.564,spring,arch,2.517,.163,.398,'PaleBrick')
    ledge(p,w,.568,13.315,.278,.193)
def high_bays(p,sy):
    # Pl. 7. The gallery above the central pier has a single narrow light.
    for i in (-1,1):
        a=p.sub(6.861*i,35.312)
        light_strip(a,8.722,i+sy,True)
    a=p.sub(0,35.309)
    a.box('OldBrick',0,0,12.856,5.023,1.112,1.868)
    large_light(a,2.91,1.11,14.693,19.752,1.375,23.426,2,'OldBrick')
    for s in (-1,1):
        a.box('PaleBrick',s*1.975,0,14.703,1.062,1.119,8.713)
        fabric(a.sub(s*1.975),.926,.561,14.94,23.172,sy*43+s,.39)
    ledge(a,5.012,.558,13.291,.271,.166)
    ledge(a,5.012,.537,22.877,.283,.164)
def arch_trim(p,m,x,y,z,r,d,t,n,drop,rise=None):
    # A trim laid over another arch needs a return below the common
    # spring. Extend only its two ends. All other sections, including
    # those at the crown, agree with Frame.arch.
    rise=r if rise is None else rise
    def pt(i,dr):
        if i==0:return (x+r+dr,z-drop)
        if i==n:return (x-r-dr,z-drop)
        a=radians(180*i/n)
        return (x+(r+dr)*cos(a),z+(rise+dr)*sin(a))
    p.profile(m,[pt(i,0.) for i in range(n+1)]+[pt(i,t) for i in range(n,-1,-1)],y,d)

def barrel_crown(p,centre,r,start,y0,y1,z,rise,n=23,depth=.101):
    # Lead back of the transverse half barrel, sheets folded towards the edges.
    d=y1-y0
    def pt(i,j):
        t=pi*i/n
        return (centre-r*cos(t),y0+j*d,z+rise*sin(t)+start*(1.-j))
    for i in range(n):
        a,b,c,e=pt(i,0),pt(i+1,0),pt(i+1,1),pt(i,1)
        p.face('Lead',[a,b,c,e],c=.881+.051*(i%3))
        if i%2==0:p.beam('Lead',a,e,.059,.071,c=.721)
        for j in np.linspace(0.,1.,max(3,round(d/.982))):
            p.beam('Lead',pt(i,j),pt(i+1,j),.062,.059,c=.692)
        if i==0:p.beam('Lead',b,a,.083,.133,c=.719)
    for j in (0,1):
        # The masonry over the relieving arch is bounded by the lead roll.
        outline=[(pt(i,j)[0],pt(i,j)[2]) for i in range(n+1)]
        p.profile('OldBrick',outline,y1 if j else y0,depth,.847)
        arch_trim(p,'Lead',centre,y1+.028 if j else y0,z+start*(1.-j),
                  r-.112,.236,.136,27,.008,rise=rise-.104)
def calotte(p,rx,ry,base,h,n=42,m=10,skirt=1.784):
    """Lead skin on a shallow domical vault. Flatten towards the springing
    and merge into the falling side surfaces, avoiding an applied drum."""
    def pt(i,j):
        t=tau*i/n;v=(j/m)
        return (rx*cos(t)*v,ry*sin(t)*v,base+h*(1.-v*v)**.852)
    def norm(i,j):
        x,y,z=pt(i,j)
        return unit((1.717*h*x/(rx*rx),1.717*h*y/(ry*ry),max(.19,(1.-(j/m)**2)**.148)))
    for i in range(n):
        for j in range(m):
            rim=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            if j==0:rim.pop(-1)
            p.face('Lead',[pt(*s) for s in rim],c=.878+.038*((i*7)%4),normal=[norm(*s) for s in rim])
            if i%2==0 or j>=5:p.rod('Lead',pt(i,j),pt(i,j+1),.038,n=5,c=.694)
            if j in (4,8):p.rod('Lead',pt(i,j),pt(i+1,j),.026,n=5,c=.741)
        a=pt(i,m);b=pt(i+1,m)
        p.face('Lead',[(a[0],a[1],base-skirt),(b[0],b[1],base-skirt),b,a],.864)
    p.drum('Lead',0,0,base+h-.083,.312,.134,n=25,b=.015,c=.811)
def middle_cover(p):
    body=Frame(Piece('CrownHall'+str(round(p.a))),a=p.a)
    body.box('OldBrick',0,26.683,22.929,22.436,18.293,.451)
    def slope(x,y):
        shoulder=max(0.,1.-(abs(abs(x)-6.858)/4.315)**2)
        return 23.461+.143*(36.2-y)+.571*shoulder*max(0.,(y-26.)*.099)+.019*sin(.789*x+1.176*y)
    folded(body,-11.374,11.374,18.179,36.198,slope,23.196,pitch=.744,step=.913)
    for j in [-1,1]:
        calotte(body.sub(j*6.839,25.589),3.999,4.321,24.883,1.528,36)
        barrel_crown(body,6.861*j,3.943,.391,29.4,36.103,23.51,1.614)
        chute(body,j*10.818,36.201,23.577,.882)
        chute(body,j*2.79,36.201,23.523,.934)
    # No exposed gold behind the gallery order.
    body.box('PaleBrick',0,18.303,23.052,22.489,.631,3.633,.021,c=.903)
    ledge(body,22.718,18.589,26.42,.441,.217)
    fabric(body,22.34,18.621,25.333,26.178,8332+int(p.a),.739)
    body.mesh.save()
def end_cover(sx,sy):
    name='Crown'+('E' if sx>0 else 'W')+('S' if sy>0 else 'N')
    p=Frame(Piece(name),a=0 if sy>0 else 180)
    k=sx*sy
    # A common apron below the 24.729 m sills. Previously the buried
    # return rose above the heads of the five adjoining conch lights.
    # Keep even the underside of the shallow caps above the gallery's
    # 23.567 m ceiling. The outer eave and gargoyles stay on their axes.
    def span(lo,hi):return (lo,hi) if k>0 else (-hi,-lo)
    def slope(x,y):
        return (24.49-.032*max(0.,y-18.42)-.019*max(0.,abs(x)-31.43)
                -.011*max(0.,18.42-y)+.012*sin(1.717*abs(x)-.516*y))
    # Scribe both wings of the apron into the shell between the gold and
    # the lead. Share an actual row of vertices across the dog-leg, with
    # no flashing or vertical curtain crossing the other roof.
    cx,cy=25.1245,14.64015
    x0,x1,y0=18.788,39.251,19.047
    corner=mix(x0,x1,15/26)
    radius=hypot(corner-cx,y0-cy)
    def cut(axis):
        return sqrt(max(0.,radius**2-axis*axis))
    def shoulder(x,y):
        inset=max(0.,cy+cut(abs(x)-cx)-y0)
        return x,y+inset*(36.223-y)/(36.223-y0)
    def cheek(x,y):
        inset=max(0.,cx+cut(y-cy)-corner)
        return x+k*inset*(x1-abs(x))/(x1-corner),y
    def joint(a,b):
        return (abs(a[1]-y0)<1.e-6 and abs(b[1]-y0)<1.e-6
                and min(abs(a[0]),abs(b[0]))>corner-1.e-6)
    pitch=(x1-x0)/26
    folded(p,*span(x0,x1),y0,36.223,slope,22.962,pitch=pitch,step=.829,curve=shoulder,joint=joint)
    folded(p,*span(corner,x1),8.041,y0,slope,22.962,pitch=pitch,step=.741,curve=cheek,joint=joint)
    # The upper aisle vaults retain a separate domical rise and transverse
    # barrel. Their shallow run leaves a view of the sky over the sill.
    calotte(p.sub(k*26.998,26.56),6.291,3.914,24.148,1.117,48,12,skirt=.413)
    barrel_crown(p,k*26.876,5.414,.484,29.331,36.094,23.732,1.326,n=29)
    # Rebate the two back corners under the lead on this shallow
    # apron. Keep the exposed noses, channels and fall unchanged.
    for x,rr in [(19.619,.911),(33.752,1.),(38.244,.829)]:
        chute(p,k*x,36.19,slope(x,36.164)-.142,rr,heel=.024)
    # Entry between the gallery end and the narthex / eastern return.
    if sx>0:
        a=p.sub(k*38.76,26.,0,-90*k)
        barrel_crown(a,0.,5.012,.461,-6.688,.612,23.721,1.358)
        for u in (-7.167,7.441):chute(a,u,.628,23.088,.831)
    p.mesh.save()


def recessed(p,x,z,w,h,close,face='Dark',d=.462):
    """Small openings in the thickness of the staircase pier."""
    a=p.sub(x,0,z);r=.5*w;spring=h-r
    a.profile(face,[(-r,0.),(r,0.)]+[(r*cos(i*pi/18),spring+r*sin(i*pi/18)) for i in range(19)],.011,.068,.741)
    a.arch('FiredPatch',0,.5*d,spring+.009,r,d,.184,n=19,c=.717,rise=r-.009)
    ringwork(a,0,d-.065,spring,r,r,.15,.283,'OldBrick',True)
    for s in [-1,1]:
        a.box('OldBrick',s*(r+.128),d*.5-.011,-.133,.293,d,spring+.17,.021,c=.873,chip=.921)
        a.box('Bedrock',s*(r+.106),d*.5,spring-.151,.302,d+.18,.212,.012,c=.775)
    a.box('Bedrock',0,.491*d,-.161,w+.637,d+.293,.183,.024,c=.75,offset=True,chip=.921)
    if close:
        for j in range(4):
            a.box('Iron',(j-1.5)*w*.211,.169,0,.031,.052,spring+r*sqrt(1.-((j-1.5)*.423)**2),.003,c=.745)
        for z0 in np.arange(.177,spring,.392):a.box('Iron',0,.178,z0,w,.037,.032,c=.799)
    if face=='Wood':
        for j in range(10):
            x=w*((j+.5)/10-.5)
            a.box('Cedar' if j%3 else 'Pine',x,.056,.023,w*.1-.007,.064,spring-.037,.007,c=.649,grain=3,offset=True)
            for v in (.381,spring-.391):
                a.rod('Iron',(x,.106,v),(x,.187,v),.038,n=8)
        for v in (.381,spring-.391):a.box('Iron',0,.138,v-.047,w,.069,.108,.009,c=.723)
        a.box('Iron',.231,.131,1.066,.181,.149,.251,.006)
        a.sub(.231,.229,1.057).rod('Iron',(-.118,0,0),(.111,0,0),.028,n=8)
        a.box('Limestone',0,d*.5,spring-.087,w+.622,d+.117,.142,.013,c=.891,chip=.739)
        return
    if a.rng.random()<.458:runoff(a,.157,.018,-.146,1.037,.063)
def stair_front(p,w,sx,sy):
    # Compartment for access to the upper works. Ground-level ashlar carries
    # a much taller, narrower brick spine and a round-headed top opening.
    k=sx*sy
    ledge(p,w,.078,-.096,.437,.341,'Bedrock')
    ashlar(p,w,.019,.204,11,.464,.178)
    ashlar(p,w,-.024,5.298,2,.411,.178,1)
    recessed(p,-k*.881,.118,1.271,3.093,False,'Wood',.427)
    for x,z,hh in [(1.142,4.91,2.969),(-.824,8.533,2.954),(.914,11.811,2.247),(-.759,15.616,3.628),(.787,19.757,2.716)]:
        wing=sx<0 and z>5.
        if wing and z<12. and sy<0:continue
        xx=x*k
        r=.864 if wing else .531
        for side in [0,1] if wing else [0]:
            u=xx+side*copysign(2.406,-xx)
            f=p.sub(u)
            recessed(f,0,z,2*r,hh,True,'Dark' if z>7. else 'LimePatch',.357)
            if side==0:fabric(p.sub(-copysign(2.612,u)),1.996,.006,z-.277,z+hh,round(z*15+k),.783)
    for i in range(4):
        u=(i-1.5)*1.682
        if i!=2:fabric(p.sub(u),1.612,.006,6.328,23.152,round(p.x*7)+i,.324)
    ledge(p,w,.013,23.193,.221,.214,'Bedrock')
def abutment(a,w,d,sx,sy,outer):
    """Plates 3/6/7/8/27. Solid abutments with a parapeted roof walk
    between them. Keep the corresponding arches clear in the galleries."""
    b=a.sub(a=0 if sy>0 else 180)
    if outer:
        main=6.719;front=d*.5-.048
        b.box('OldBrick',0,-.166,23.404,w-.3,d-.279,9.147,.042,c=.942)
        b.box('PaleBrick',0,-.024,31.972,main,d-.03,5.762,.023,c=.857)
        face=b.sub(0,front+.038)
        fabric(face,main-.24,.007,32.316,37.414,round(a.x+a.y),1.073)
        f=b.sub(0,front-.251)
        k=sy*sx
        for i,z in enumerate([24.461,27.664,30.643,33.962]):
            x=k*(.124 if i%2 else -.558)
            g=face if i==3 else f
            recessed(g,x,z,.684+.091*(i%3),1.177,False,'Dark',.261 if i<3 else .317)
            fabric(g.sub(-copysign(2.09,x)),1.413,.012,z-.447,z+1.639,239+i+sx*63,.521)
        for side in (-1,1):
            c=b.sub(side*(w*.5-.149),-.166,0,-side*90)
            fabric(c,d-.413,.012,25.167,31.39,round(a.y)+side,.684)
        # Narrow upper stair chamber with arched cap against the outer face.
        b.box('OldBrick',0,1.368,36.719,3.996,4.092,2.384,.022,c=.927)
        g=b.sub(0,3.438)
        recessed(g,0,36.493,1.344,2.046,True,'Dark',.244)
        ringwork(g,0,.013,38.214,1.924,1.92,.277,.34,'PaleBrick')
        b.profile('PaleBrick',[(-2.,38.251),(2.,38.251)]+[(2.*cos(pi*i/27),38.759+1.859*sin(pi*i/27)) for i in range(28)],1.381,4.202)
        b.arch('Lead',0,1.39,38.751,1.977,4.453,.139,n=33,rise=1.861)
        for j in range(7):b.arch('Lead',0,3.592-j*.727,38.741,2.057,.09,.092,n=31,rise=1.948,c=.793)
        for sign in (-1,1):
            lo,hi=sorted([sign*1.94,sign*3.478])
            folded(b,lo,hi,-d*.484,d*.513,lambda x,y:37.753+.198*(3.58-abs(x)),37.562,pitch=.763)
        b.box('Lead',0,-2.127,37.63,4.01,3.146,.141,c=.828)
    else:
        b.box('PaleBrick',0,.816,34.881,w-.119,d-1.88,5.895,.054,c=.926)
        b.box('Limestone',0,0,40.451,w+.156,d+.213,.286,.026,c=.819)
        folded(b,-w*.53,w*.53,-d*.519,d*.519,lambda x,y:41.189-.058*y-.043*abs(x),40.578)
        for side in (-1,1):
            # Centre the plaster on the recessed upper block itself.
            face=b.sub(side*(w-.119)*.5,.816,0,-side*90)
            fabric(face,d-2.08,.003,35.828,40.241,round(a.x*71+a.y*3.),.88)
            recessed(face,.046+.816*side,36.833,1.146,1.961,True,'Dark',.244)
def ridge_walk(a):
    # Solid transverse load path above the passage roughly follows the side
    # section. Upper service route has two breast-high screened flanks.
    a.box('PaleBrick',0,0,23.332,6.733,6.276,12.887,.037,c=.881)
    for i in range(17):
        y=3.069-i*.378
        h=36.204+.196*i
        a.box('OldBrick',0,y,36.113,6.726,.388,h-36.097,.007,c=.913)
        a.box('Lead',0,y,h-.01,6.818,.419,.126,.018,c=.74)
    for s in (-1,1):
        a.sub(s*3.23,0,0,-90).profile('PaleBrick',[(-3.223,35.467),(3.136,35.467),(3.136,40.339),(-3.223,37.138)],0,.582,.933)
        a.beam('Lead',(s*3.211,3.264,37.168),(s*3.211,-3.173,40.461),.73,.181,c=.796)
        side=a.sub(s*3.36,0,0,-90*s)
        fabric(side,5.756,.016,27.841,35.749,round(a.x*3+a.y)+s,.763)


def bema_end(p,q,R,skirt,revet,bands):
    # Make large openings on axes at 0 and +/-48 degrees. Radius and chord
    # widths are inferred from the gallery drawing. Outermost returns meet
    # the existing side masonry and the vault lining is kept inside.
    for j,(angle,half) in enumerate([(-80.,10.),(-47.,23.),(0.,24.),(47.,23.),(80.,10.)]):
        rad=R-.045
        thick=1.373
        reach=rad+thick
        b=p.sub(a=angle)
        a=b.sub(y=rad+thick*.5)
        u=q.sub(a=angle).sub(y=rad+thick*.5)
        span=tan(radians(half))
        w=2*reach*span+.022
        inside=2*rad*span+.03
        u.box('Collision',0,0,-.61,w,thick+.041,13.471)
        # The raking angle at each joint is solid, including between reveals.
        a.box('PaleBrick',0,0,-.64,w,thick,5.547)
        a.box('Bedrock',0,.542,-.62,w+.016,.493,1.891,.017,c=.787)
        ledge(a,w,.634,1.228,.373,.529,'Limestone')
        revet(a.sub(0,-thick*.5,0,180),inside,4.579,'Pavonazzetto','RedMarble',seed=j+4)
        ashlar(a,w,.737,-.609,4,.478,.233,1)
        fabric(a,w,.693,1.771,4.462,j*47,.913)
        # Seat the last course beneath the circular inner lining at
        # 23.106 m. The polygonal backing must stop east of the arch.
        def upper(y,d,width):
            if abs(angle)!=80.:return a,width
            radial=rad+.5*thick+y-.5*d
            cut=max(0.,width*.5+(.025-radial*cos(radians(80)))/sin(radians(80)))
            return a.sub(copysign(.5*cut,angle)),width-cut
        for level,(lo,spring,ht) in enumerate([(4.771,10.194,13.368),(13.768,18.909,23.043)]):
            m='PaleBrick' if j!=1 else 'OldBrick'
            if j in (0,4):
                a.box(m,0,0,lo-.013,w,thick,ht-lo+(.051 if level else .121))
                a.box('GoldVault' if level else 'Giallo',0,-.687,lo-.058,inside,.11,ht-lo+(.094 if level else .131))
                fabric(a,w,.688,lo+.81,ht-.88,j+level,.792)
            else:
                sz=(2.914 if angle else 2.981)-.048*level
                rise=sz*.46
                large_light(a,sz,thick,lo,spring,rise,ht,2,m,'Giallo' if not level else 'GoldVault')
                a.spandrel('GoldVault',0,-.687,spring,sz*.5,.105,ht,n=27,rise=rise)
                a.arch('BlueSmalt',0,-.706,spring,sz*.5,.179,.124,n=28,rise=rise)
                for s in [-1,1]:
                    x=s*(w+sz)*.25
                    a.box(m,x,0,lo-.026,(w-sz)*.5+.012,thick,ht-lo+.062)
                    a.box('Giallo' if not level else 'GoldVault',s*(inside+sz)*.25,-.692,lo-.01,(inside-sz)*.5+.036,.102,ht-lo+.016)
                    fabric(a.sub(x),.481*(w-sz),.691,lo+.057,ht-.475,19*j+7*level+s,.819)
                if not level or j==2:
                    ringwork(a,0,.651,spring,sz*.5+.531,rise+.546,.159,.249,m,True)
                    runoff(a,.346,.682,lo-.272,.746,.041)
            a.box('Proconnesian',0,-.552,ht-.246,inside+.021,.459,.291,.017,c=.909)
        a.box('OldBrick',0,0,13.219,w+.026,thick,.637)
        skirt(a.sub(0,-.686,0,180),inside)
        # The inside cornice runs on the circle as a single assembly.
        for side in (-1,1):
            a.box('GoldVault',side*(inside*.5-.019),-.711,13.712,.196,.144,9.074,.011,c=.946)
        # The longitudinal panel edge and the shallower end facet meet
        # at 70 degrees on the apse. Turn glass over both mitres.
        if abs(angle)==80.:
            a.box('GoldVault',copysign(1.291,angle),-.759,13.662,.247,.164,9.062,.014,c=.957)
            a.box('Giallo',copysign(1.291,angle),-.762,4.668,.241,.162,8.143,.013,c=.963)
        bed,width=upper(.673,.297,w)
        ledge(bed,width,.673,22.919,.297,.27,'Bedrock')
        bed,width=upper(.286,thick-.287,w+.043)
        bed.box('OldBrick',0,.286,23.034,width,thick-.287,.701)
        bed,width=upper(.364,thick+.18,w+.141)
        bed.box('Lead',0,.364,23.673,width,thick+.18,.166,.027,c=.821)
        # Lead flashing runs from the polygon to the curved extrados.
        f=b.sub(y=rad-.027)
        # End the two outer flashings east of the bema inscription.
        left,right=-w*.5,w*.5
        if angle==80.:left=-.954
        if angle==-80.:right=.954
        folded(f,left,right,.407,1.507,lambda x,y:24.367+.248*(1.-abs(x)/3.651)-.334*y,23.697,pitch=.645,step=.662)
        if angle in (-47.,47.):chute(a,copysign(2.362,angle),.951,23.818,.912)
        p.mesh.flush()
