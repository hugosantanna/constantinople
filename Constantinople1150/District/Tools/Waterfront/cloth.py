"""Close-up garment features on the Regia working tunic. Dimensions in metres."""
import numpy as np
from scipy.interpolate import CubicSpline
from motion import ease
from figure import unitrow
from tailor import normals
from footwear import low_boot,discard
from leatherwork import fit as fit_belt
from scipy.ndimage import gaussian_filter1d


def neck(v):
    # The folded edge, facing and cloth at the seam use one shared warp.
    x,y,z=v.T
    a=np.arctan2(x,y-.022)
    yoke=ease((z-1.352)/.092)*ease((.181-abs(x))/.084)
    out=v.copy()
    out[:,0]+=yoke*x*.25
    out[:,1]+=yoke*(y-.026)*.084
    slope=ease((.91-np.cos(a))/.91)
    out[:,2]-=yoke*(.014+.007*slope+.0021*np.cos(2.*a)+.0016*np.sin(6.*a+1.43))
    shoulder=ease((z-1.356)/.093)*ease((abs(x)-.081)/.071)
    out[:,2]-=(.020+.008*ease((.211-abs(x))/.054))*shoulder
    return out


def shoulder(v):
    # Apply one slope to both pattern pieces across the armhole. The
    # collar itself, the elbow centres and the rig stay in place.
    x=abs(v[:,:,0])
    fall=ease((x-.127)/.088)*(.015+.005*ease((x-.191)/.060))
    v[:,:,2]-=fall*ease((v[:,:,2]-1.323)/.098)
    return v


def pressure(x):
    """A fabric ridge with a narrow compressed hollow beside it."""
    return np.exp(-x*x)-.53*np.exp(-((x-1.27)/.71)**2)


def yoke(v,u):
    # Join the chest smoothly into the shoulders without the stock
    # horizontal step. The last four pattern rows seat the facing.
    b=len(v)-10
    start=b-37
    side=abs(np.sin(u[0]))
    x=np.sin(u[0])
    a=v[start]
    d=v[b]
    p=a+10.5*(a-v[start-1])
    p[:,2]=a[:,2]+.069+.037*side
    p[:,0]-=.024*x
    q=(.3*a+.7*d)
    q[:,2]=d[:,2]-.015-.011*side
    q[:,0]-=x*(.058+.074*side**2)
    q[:,1]+=.021*np.cos(u[0])
    t=np.linspace(0.,1.,b-start+1)[:,None,None]
    r=1.-t
    top=r**3*a+3.*r*r*t*p+3.*t*t*r*q+t**3*d
    armpit=np.abs(np.sin(u[0]))
    normal=unitrow((top-[0.,.021,0.])*[1.,1.,.0])
    f=t[:,:,0]
    # A bias pull from each shoulder into the armhole.
    crease=pressure((armpit-.712-.106*f-.038*np.cos(u*2))/.061)
    top+=normal*(.0097*np.sin(f*np.pi)*crease)[:,:,None]
    v[start:b+1]=top
    return v


def split_neck(suit):
    # Fit a short slit to the centre line in the actual curved panel.
    # Stop the lining inside the facing rather than above the throat.
    _,v,w,*_=suit.buffers[suit.pieces['tunic'][0]]
    panel=v.reshape(-1,209,3)
    weights=w.reshape(-1,209,w.shape[1])
    _,v,w,*_=suit.buffers[suit.pieces['collar'][0]]
    facing=v.reshape(-1,105,3)
    fw=w.reshape(-1,105,w.shape[1])
    bottom=facing[4,0,2]-.071
    first=np.argmin(abs(panel[:-10,0,2]-bottom))
    line=np.vstack([panel[first:-10,0],facing[:5,0]])
    bones=np.vstack([weights[first:-10,0],fw[:5,0]])
    # Sample at even distance so the stitches do not stretch at the turn.
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    t=np.linspace(0.,1.,32)
    def sample(a):
        return np.stack([np.interp(t*arc[-1],arc,x) for x in a.T],axis=-1)
    line=sample(line)
    bones=sample(bones)
    n=unitrow(np.cross(np.gradient(line,axis=0),[1.,0.,0.]))
    n=unitrow(gaussian_filter1d(n,2.,axis=0,mode='nearest'))
    x=.00058+.0038*t+.0054*t**4
    x+=.00055*np.sin(t*14.)+.00021*np.sin(27*t)
    # The narrow centre is in the shadow between the two linen folds.
    cols=np.array([1.,.86,.62,.29,0.,-.24,-.53,-.83,-1.])
    depth=np.array([.0012,.0018,.0023,.0019,.00091,.0017,.0024,.0016,.0012])
    start=1.-ease(t/.109)
    mid=line[:,None,:]+n[:,None,:]*(depth[None,:,None]-.0027*start[:,None,None])
    mid[:,:,0]+=x[:,None]*cols+.00069*np.sin(11*t[:,None])
    shade=np.array([.39,.63,.87,.77,.22,.66,.91,.72,.35])
    suit.sheet('Linen',mid,bones[:,None],shade[None,:,None]*suit.cut.cream,
               cyclic=False,scale=.224,tag='opening')
    for index,g in [(0,1),(-1,-1)]:
        inner=mid[:,index]
        edge=inner+n*.00064+[g*.0007,0.,0.]
        width=np.array([.0,.00086,.0022,.0042,.0057])
        lip=edge[:,None,:]+n[:,None,:]*np.array([-.001,.0006,.0007,-.0001,-.004])[None,:,None]
        lip[:,:,0]+=g*width*(1.-start[:,None]*.93)
        lip-=n[:,None,:]*start[:,None,None]*.00171
        colour=suit.dye[None,None,:]*np.array([.62,1.13,1.,.86,.61])[None,:,None]
        suit.sheet('Homespun',lip,bones[:,None],colour,flip=g>0,cyclic=False,tag='opening')
        stitches(suit,lip[:,2],bones,n,suit.dye*[1.48,1.71,1.92],'slit stitches',r=.00039)


def compress(suit,v,u):
    """Ease the surplus wool into the belt without an overhanging ledge."""
    waist=suit.a.joint('pelvis')[2]+(.148+suit.cut.waist)*suit.k
    i=np.argmin(abs(v[:,:,2].mean(1)-waist))
    # Keep the original belt seat and the lower chest. The old pattern
    # turns back on itself over the belt. Spread those rows up the body.
    lo,hi=i+3,i+24
    rows=np.arange(lo,hi+1)-i
    height=np.interp(rows,[3,5,8,12,16,20,24],[.016,.022,.031,.046,.063,.083,.105])
    b=(height-height[0])/(height[-1]-height[0])
    h=height[:,None]
    tuck=(.0042*np.sin(u*4+.71)+.0031*np.cos(u*7+1.88)
           +.0026*np.sin(u*11+.37)+.0014*np.cos(u*15+.19))
    start=v[lo,:,2]
    z=start+h-height[0]+b[:,None]*(v[hi,:,2]-start-height[-1]+height[0])
    z+=tuck*np.sin(np.pi*b)[:,None]
    v[lo:hi+1,:,2]=z
    # Soften the turn by controlling the circumference, not each fold.
    factors=np.interp(rows,[3,5,8,12,16,20,24],[1.,.998,.974,.974,.99,1.,1.])
    v[lo:hi+1,:,:2]=(v[lo:hi+1,:,:2]-[0.,.021])*factors[:,None,None]+[0.,.021]
    # The belt already fits in plan. Take up fullness front to back
    # above it, spreading the reduction upwards as far as the lower ribs.
    height=v[:,:,2].mean(1)[:,None]-waist
    front=np.maximum(np.cos(u),0.)
    back=np.maximum(-np.cos(u),0.)
    take=np.interp(height,[.014,.025,.045,.058,.084,.129,.189],[0.,.21,.74,1.,.84,.48,0.])
    v[:,:,1]+=take*(.016*back**1.55-.027*front**1.35)
    return v


def skirt_cut(v,h,u):
    # Ease the hip from the belt and slope the skirt through the old
    # contrasting border. Preserve the travelling allowance at the knee.
    depth=np.maximum(-h,0.)
    scale=np.interp(depth,[0.,.016,.032,.05,.078,.10,.18,.3,.41,.54],
                         [1.,1.,.984,.91,.851,.895,.951,.972,.972,.965])
    v[:,:,0]*=scale
    v[:,:,1]=.021+(v[:,:,1]-.021)*(1.-(1.-scale)*.48)
    hem=v[:,:,2].mean(1)[0]
    distance=v[:,:,2].mean(1)[:,None]-hem
    # Hem ripples here are small enough to let the folds set the outline.
    t=ease((.183-distance)/.152)
    v[:,:,2]+=.63*t*(v[:,:,2].mean(1)[:,None]-v[:,:,2])
    v[:,:,1]-=.016*t*np.maximum(0.,np.cos(u))**2
    i=np.nonzero(distance[:,0]>.083)[0][0]
    length=distance[:i]
    r=length/distance[i]
    slope=np.array([.010,.014])*unitrow((v[i,:,:2]-[0.,.021]))
    v[:i,:,:2]=v[i,:,:2]+(1.-r[:,:,None])*slope
    # Keep the knee sweep in front and taper the extra cloth behind.
    turn=ease((.315-distance)/.259)
    v[:,:,1]+=turn*(.017*np.maximum(0.,-np.cos(u))**2-.005*np.maximum(0.,np.cos(u))**2)
    return v


def drape(suit,vertices):
    # Separate the structural cut (including the travel allowance at
    # the knees) from the ridges that terminate in the leather girdle.
    v=vertices[:,:-1].copy()
    u=np.arange(v.shape[1])[None,:]*2.*np.pi/v.shape[1]
    z=v[:,:,2].mean(1)[:,None]
    mid=suit.a.joint('pelvis')[2]+(.148+suit.cut.waist)*suit.k
    h=z-mid
    free=ease((-.009-h)/.081)
    gathered=ease((h-.012)/.025)
    upper=ease((z-1.37)/.067)
    ridge=gaussian_filter1d(v,4.6,axis=1,mode='wrap')
    # A compensation for the small loss of girth from smoothing.
    ridge[:,:,:2]*=1.009
    amount=(.93-.29*free)*(1.-upper)
    v+=(ridge-v)*amount[:,:,None]
    # Bring the chest away from the tight horizontal rows of the old cut.
    mellow=gaussian_filter1d(v,3.1,axis=0,mode='nearest')
    upper_body=gathered*ease((h-.031)/.066)*ease((1.421-z)/.078)
    v[:,:,:2]+=(mellow-v)[:,:,:2]*upper_body[:,:,None]*.88
    v=skirt_cut(v,h,u)
    # Worn linen beneath the wool narrows the drop off the shoulder.
    v[:,:,2]-=.005*ease((z-1.375)/.059)*ease((1.481-z)/.046)
    radial=unitrow((v-[0.,.021,0.])*[1.,1.,0.])
    skirt=.0
    rng=np.random.default_rng(2841)
    # Fan pleats from the waist to the hem. Vary root, depth, taper and
    # run so the creases do not read as regularly spaced fluting.
    for a in np.arange(19)*2.*np.pi/19:
        axis=a+rng.uniform(-.122,.122)+rng.uniform(-.30,.30)*h
        span=rng.uniform(.061,.147)*(.67+.62*free)
        angle=u-axis+.032*np.sin(4*u-8*h)
        phi=np.arctan2(np.sin(angle),np.cos(angle))
        skirt=skirt+rng.uniform(.008,.023)*pressure(phi/span)
    skirt+=.0034*np.sin(11*u+.36*np.sin(7*u)+h*5)
    r=(.55+.45*free)*ease((-h-.014)/.018)*skirt
    # A thin compressed band at the belt and short bias gathers above.
    r+=.0041*free*pressure(np.sin(6*u+np.cos(4*u-2*h)+h*1.32)*3.)
    r-=.010*np.exp(-((h-.037)/.039)**2)
    for a in np.arange(22)*2.*np.pi/22.:
        phi=u-a-rng.uniform(-.117,.117)-h*rng.uniform(-3.7,3.7)
        phi+=.021*np.cos(13*h+8*u)
        width=rng.uniform(.064,.144)+np.maximum(h,0)*.28
        x=np.arctan2(np.sin(phi),np.cos(phi))/width
        rise=rng.uniform(.047,.134)
        r+=gathered*rng.uniform(.005,.019)*pressure(x)*np.exp(-((h-.045)/rise)**2)
    # A few long diagonals run inwards from the armpits, leaving the
    # front of the chest softer and more open than the elbow gathers.
    side=np.sin(u)
    armpit=np.exp(-((abs(side)-.86)/.315)**2)
    tension=armpit*ease((h-.048)/.10)*ease((1.431-z)/.067)
    r+=.0085*tension*pressure((h-.076-abs(side)*.195+.020*np.cos(u+2.))/.026)
    r-=.0051*tension*pressure((abs(side)-.843+.35*(z-1.312))/.07)
    # A relaxed garment pulls toward the opposite hip. Leave a quiet
    # centre field between the two sleeve heads.
    diagonal=pressure((h-.131-.052*np.sin(u-.2)-.049*np.cos(2.*u+.78))/.024)
    r+=upper_body*(.0061*diagonal+.0039*np.cos(17*u-7*h)*abs(side)**4)
    r+=.0046*upper_body*np.sin(5*u+12*h+.7*np.cos(3*u))
    r+=.0027*upper_body*np.cos(9*u+6.8*h)
    r+=.0081*gathered*np.exp(-((h-.077)/.059)**2)*pressure((h-.084+.035*np.cos(u*3+.5))/.021)
    v+=r[:,:,None]*radial
    v=compress(suit,v,u)
    v=neck(v.reshape(-1,3)).reshape(v.shape)
    v=shoulder(yoke(v,u))
    return np.concatenate((v,v[:,:1]),1)


def wear(v,colour,sleeve=False):
    # Exposed folds lose dye faster than compressed hollows. Average on
    # the uncut pattern, so the duplicate at the UV seam gets the same tint.
    surface=v[:,:-1]
    radial=unitrow(surface-surface.mean(1,keepdims=True))
    across=gaussian_filter1d(surface,3.4 if sleeve else 5.1,axis=1,mode='wrap')
    along=gaussian_filter1d(surface,3.1,axis=0,mode='nearest')
    depth=np.sum(radial*(surface-across),axis=2)
    depth-=depth.mean(1,keepdims=True)
    relief=depth+np.sum(radial*(surface-along),axis=2)*(.97 if sleeve else .61)
    ridges=np.tanh(relief/(.0051 if sleeve else .0074))
    t=np.linspace(0.,1.,len(v))[:,None]
    # Keep the turned edges and underarm seam distinct from the sleeve.
    if sleeve:
        ridges*=ease((t-.054)/.082)*ease((.94-t)/.16)
        rub=.52*np.exp(-((t-.53)/.164)**2)+.46*np.exp(-((t-.101)/.07)**2)
    else:
        ridges*=ease(t/.063)*ease((.94-t)/.17)
        rub=.53*np.exp(-((t-.026)/.052)**2)+.72*ease((t-.76)/.17)
    base=colour[:,:-1]*[1.19,1.32,1.28]
    # A small warmer, less saturated change simulates wear on high spots.
    light=np.clip(ridges,0.,1.)+.69*rub
    dyed=base*(1.+.246*ridges[:,:,None])+light[:,:,None]*[.045,.029,.021]
    return np.concatenate((dyed,dyed[:,:1]),1)


def sleeves(side):
    def shape(v):
        # Project the old corrugated profile on a smoother cross-section
        # while preserving the rig's forearm, elbow and shoulder centres.
        h,w,_=v.shape
        c=v[:,:-1].mean(1,keepdims=True)
        radial=unitrow(gaussian_filter1d((v-c)[:,:-1],3.,axis=1,mode='wrap'))
        n=np.concatenate((radial,radial[:,:1]),1)
        size=np.linalg.norm(v-c,axis=2)[:,:-1].mean(1)[:,None]
        radius=gaussian_filter1d(size,2.1,axis=0,mode='nearest')
        t=np.linspace(0.,1.,h)[:,None]
        a=np.linspace(0.,np.pi*2,w)[None,:]
        elbow=np.exp(-((t-.55)/.122)**2)
        peak=np.exp(-((t-.87)/.146)**2)
        # Local compression on the inside of the bent elbow. The ridges
        # turn in different directions and stop on the stretched side.
        r=.0033*np.sin(6*a+side+3.1*t)+.0021*np.cos(4*a+5*t)
        for centre,width,skew,scale,phase in (
                (.223,.018,.009,.0031,.2),(.291,.024,-.029,.003,.54),
                (.351,.021,-.021,.0037,.32),(.418,.027,-.023,.0041,1.38),
                (.474,.019,.017,.007,1.22),(.532,.021,.029,.0083,.46),
                (.593,.020,.022,.0077,1.24),(.651,.032,.041,.0064,1.65),
                (.753,.031,-.026,.0042,.81)):
            angle=side*a+phase+.39*side
            bias=skew*np.sin(angle)+.008*np.cos(2*angle+7*t)
            r+=scale*pressure((t-centre-bias)/width)*(.53+.51*np.cos(angle-.5))
        r+=.0042*elbow*np.cos(3*a+1.3+13*t)
        radius-=.0032*np.exp(-((t-.431)/.155)**2)
        radius-=.0055*peak+.0022*np.exp(-((t-.71)/.18)**2)
        # Keep the sleeve close to the upper arm. Taper toward the elbow
        # and let the last rings overlap the yoke at the armhole.
        radius-=.0055*np.exp(-((t-.65)/.24)**2)+.0056*np.exp(-((t-.828)/.098)**2)
        r*=.74+.43*elbow
        out=c+n*(radius+r*ease((t-.087)/.091)*ease((.969-t)/.097))[:,:,None]
        out[:,:,2]-=.016*peak*ease((t-.57)/.23)*ease((1.-t)/.10)
        # Even the closely spaced loops over the lower forearm. The
        # original doubled cuff rings can fold over after subdivision.
        q=np.linspace(.141,.96,24)[:,None,None]
        # Interpolate centre and radius separately. Unconstrained splines
        # through a compression fold can bulge past the linen at the wrist.
        v0=c[5]+n[5]*.0398
        v1=out[36]-n[36]*r[36,:,None]
        out[12:36]=v0*(1.-q)+v1*q+n[12:36]*r[12:36,:,None]*ease((q-.056)/.624)
        out[:12]=v[:12]
        return shoulder(out)
    return shape


def refine(suit,index,perimeter,warp):
    # Subdivide the pattern in both directions. Preserve the duplicates at
    # the UV cut and interpolate normalized weights along the grain.
    material,v,w,uv,f,colour,n=suit.buffers[index]
    h=len(v)//(perimeter+1)
    rows=np.arange(h)
    cols=np.arange(perimeter+1)
    u=np.linspace(0,perimeter,2*perimeter+1)
    t=np.linspace(0,h-1,3*(h-1)+1)
    def interpolate(a):
        x=a.reshape(h,perimeter+1,-1)
        return CubicSpline(cols,CubicSpline(rows,x)(t),axis=1)(u)
    vertices=warp(interpolate(v))
    weights=np.maximum(0.,interpolate(w))
    weights/=weights.sum(2,keepdims=True)
    uv=interpolate(uv)
    if perimeter==104:
        # Put a whole number of repeats around the centre-front UV cut.
        span=np.ptp(uv[:,:,0])
        uv[:,:,0]*=round(span)/span
    tint=np.clip(interpolate(colour),0.,1.)
    # Recompute smooth normals on the closed loops before the UV cut.
    suit.sheet(material,vertices[:,:-1],weights[:,:-1],tint[:,:-1],
               uv=uv,tag='sample')
    suit.buffers[index]=suit.buffers.pop()
    suit.pieces.pop('sample')


def thread(suit):
    # Interrupted stitches turn over the top of the red wool and bite into
    # its unbleached facing. Ends go back through the underlying fabric.
    _,v,w,*_=suit.buffers[suit.pieces['collar'][0]]
    top=v.reshape(-1,105,3)
    weights=w.reshape(-1,105,w.shape[1])
    # Carry the linen into the neck opening, underneath the turned edge.
    # Its free end finishes inside the neck even with the head turned.
    centre=np.array([0.,.024,0.])
    radial=top[-1,:-1]-centre
    radial[:,2]=0.
    line=top[-1,:-1]
    edges=np.stack((line+[0.,0.,.0001],line-.075*radial-[0.,0.,.0008],
                    line-.26*radial-[0.,0.,.005],line-.48*radial-[0.,0.,.011]))
    shade=suit.cut.cream[None,None,:]*np.array([.48,.62,.48,.29])[:,None,None]
    suit.sheet('Linen',edges,weights[-1,:-1],shade,scale=.224,tag='inner facing')
    rng=np.random.default_rng(806)
    q=np.linspace(0.,1.,6)[:,None]
    for i in range(104):
        a,b=top[3,i],top[4,i+1]
        side=unitrow(np.array([a[0],a[1]-.022,0.]))
        p=a+(b-a)*(.12+.73*q)
        p+=side[None,:]*(-.0011+.0024*np.sin(q*np.pi))
        p+=rng.normal(size=p.shape)*.00013
        wc=weights[3,i]+(weights[4,i+1]-weights[3,i])*q
        tint=np.array([.655,.484,.303])*rng.uniform(.69,1.17)
        suit.tube('Brocade',p,wc,.00046*rng.uniform(.71,1.13),tint,n=5,tag='stitches')
        # Short loose fibres and occasional loops interrupt the worn lip.
        for j in range(rng.integers(1,5)):
            z=rng.uniform(.00054,.0026)
            t=rng.uniform(.17,.87)
            v=top[4,i]+(top[4,i+1]-top[4,i])*t
            tangent=top[4,i+1]-top[4,i]
            strand=v+(q-.43)*tangent*rng.uniform(.25,.96)
            strand+=z*np.sin(q*np.pi)*[0.,0.,1.]
            strand+=side*(.00079*np.sin(q*5.+j)-.00036)
            strand+=rng.normal(size=strand.shape)*.00017
            suit.tube('Brocade',strand,wc,rng.uniform(.000079,.000159),tint,n=3,tag='stitches')


def roll_linen(suit):
    # Carry the warp across the upper seam, turned back on itself. At this
    # scale a several-millimetre cord would overwhelm the unbleached linen.
    seam,_,lip=suit.pieces['collar']
    mat,v,w,uv,f,col,n=suit.buffers[seam]
    points=v.reshape(-1,105,3)
    ring=points[4].copy()
    outward=unitrow((points[3]-[0.,.022,0.])*[1.,1.,0.])
    # Relax the tall facing into a low rolled welt on the shoulder line.
    a=np.arange(105)*np.pi*2./104.
    h=.0043+.0048*ease((.5-np.cos(a))/1.4)+.0012*np.sin(12.*a)+.00064*np.cos(31.*a)
    points[4]=points[3]-.0056*outward+h[:,None]*[0.,0.,1.]
    points[5]=points[4]-.0045*outward-[0.,0.,.0019]
    col=col.copy()
    col.reshape(-1,105,3)[4:]*=1.23
    suit.buffers[seam]=(mat,v,w,uv,f,col,normals(v,f))
    mat,v,w,uv,f,col,n=suit.buffers[lip]
    # Tube vertices are arranged by ring, in the same angular order.
    p=v.reshape(105,-1,3)
    p[:]=points[4,:,None,:]+.47*(p-ring[:,None,:])
    suit.buffers[lip]=(mat,v,w,uv,f,col*1.21,normals(v,f))


def stitches(suit,line,weight,outward,tint,tag,stride=2,r=.00043):
    # Small arc stitched through each layer, matching its vertex weights.
    q=np.linspace(0.,1.,5)[:,None]
    rng=np.random.default_rng(704+len(line))
    for i in range(0,len(line)-stride,stride):
        a,b=line[i],line[i+stride]
        t=.09+.73*q
        p=a+(b-a)*t+outward[i]*(r*(2.8*np.sin(q*np.pi)-.86))
        w=weight[i]+(weight[i+stride]-weight[i])*t
        suit.tube('Brocade',p,w,r,tint*rng.uniform(.76,1.08),n=4,tag=tag)


def wrist(suit,index,side):
    mat,v,w,uv,f,col,n=suit.buffers[index]
    V=v.reshape(-1,73,3)
    W=w.reshape(-1,73,w.shape[1])
    # Extend the under-tunic a centimetre beyond the outer sleeve.
    line=V[5]
    centre=line[:-1].mean(0)
    axis=unitrow(V[14,:-1].mean(0)-centre)
    n=unitrow(line-centre)
    a=np.linspace(0.,2*np.pi,73)
    wave=.00081*np.sin(7*a+side)+.00063*np.cos(11*a)
    def rows(offset,radius):
        length=np.array(offset)[:,None]+.88*wave
        width=np.array(radius)[:,None]+wave
        return centre+axis*length[:,:,None]+n*width[:,:,None]
    linen=rows([-.004,-.005,-.004,-.002,.003,.011,.023],
               [.024,.032,.035,.0365,.0365,.035,.033])
    dye=suit.cut.cream[None,None,:]*np.array([.47,.73,.87,.82,.73,.62,.41])[:,None,None]
    suit.sheet('Linen',linen[:,:-1],W[5,:-1],dye,scale=.224,tag='linen cuffs')
    stitches(suit,linen[4],W[5],n,suit.cut.cream,'cuff seams',stride=2)
    # The wool turns in and down. Keep its edge separate from the linen.
    lip=rows([.009,.0065,.006,.007,.009,.012], [.033,.036,.038,.039,.0395,.04])
    outer=np.concatenate([lip,V[12:]])
    weights=np.concatenate([W[8:9].repeat(len(lip),axis=0),W[12:]])
    tone=.92+.039*np.sin(5*a+side+.09*np.arange(len(outer))[:,None])
    tone[:6]*=np.array([.52,.69,.86,1.14,.94,.87])[:,None]
    tint=wear(outer,suit.dye*tone[:,:,None],sleeve=True)
    suit.sheet(mat,outer[:,:-1],weights[:,:-1],tint[:,:-1],scale=.38,tag='fitted sleeve')
    suit.buffers[index]=suit.buffers.pop()
    suit.pieces.pop('fitted sleeve')
    stitches(suit,outer[5],weights[5],n,suit.dye*[1.41,1.69,1.74],'cuff seams')


def hem(suit):
    i=suit.pieces['tunic'][0]
    mat,v,w,uv,f,col,n=suit.buffers[i]
    V=v.reshape(-1,209,3)
    W=w.reshape(-1,209,w.shape[1])
    radial=unitrow((V[0]-[0.,.022,0.])*[1.,1.,0.])
    lip=np.stack([V[0]-.004*radial+[0.,0.,.013],V[0]-.003*radial,
                  V[0]-.001*radial-[0.,0.,.001],V[0]])
    suit.sheet(mat,lip[:,:-1],W[0,:-1],suit.dye*.81,tag='hem')
    stitches(suit,V[6],W[6],radial,suit.dye*[1.53,1.82,1.82],'hem stitches',stride=1)
    c=col.reshape(V.shape).copy()
    c[:28]=c[28]*.96
    c[:3]*=.87
    c=wear(V,.41*c+.59*suit.dye*.926)
    c[63:68]*=.79
    suit.buffers[i]=(mat,v,w,uv,f,c.reshape(-1,3),n)


def finish(suit):
    discard(suit,['cuff','opening','braid'])
    for i in suit.pieces['collar']:
        mat,v,w,uv,f,col,n=suit.buffers[i]
        V=neck(v)
        suit.buffers[i]=(mat,V,w,uv,f,col,normals(V,f))
    trunk=suit.pieces['tunic'][0]
    refine(suit,trunk,104,lambda v:drape(suit,v))
    hem(suit)
    for j,i in enumerate(suit.pieces['sleeves']):
        refine(suit,i,36,sleeves(1-2*j))
        wrist(suit,i,1-2*j)
    roll_linen(suit)
    thread(suit)
    split_neck(suit)
    # At the turn of the neckline the two cloths share a position but
    # keep separate normals, tile scales and dye responses.
    seam=suit.pieces['collar'][0]
    mat,v,w,uv,f,col,n=suit.buffers[seam]
    V=v.reshape(-1,105,3)[:,:-1]
    W=w.reshape(-1,105,w.shape[1])[:,:-1]
    C=col.reshape(-1,105,3)[:,:-1].copy()
    suit.sheet(mat,V[:4],W[:4],C[:4],scale=.313,tag='red neck')
    suit.buffers[seam]=suit.buffers.pop()
    suit.pieces.pop('red neck')
    C[3]=suit.cut.cream*.622
    suit.sheet('Linen',V[3:],W[3:],C[3:],scale=.224,tag='neck linen')
    fit_belt(suit)
    low_boot(suit)
