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
    out[:,2]-=yoke*(.014-.015*slope+.0021*np.cos(2.*a)+.0016*np.sin(6.*a+1.43))
    shoulder=ease((z-1.356)/.093)*ease((abs(x)-.081)/.071)
    out[:,2]-=(.020+.008*ease((.211-abs(x))/.054))*shoulder
    return out


def pressure(x):
    """A fabric ridge with a narrow compressed hollow beside it."""
    return np.exp(-x*x)-.53*np.exp(-((x-1.27)/.71)**2)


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
    # Worn linen beneath the wool narrows the drop off the shoulder.
    v[:,:,2]-=.005*ease((z-1.375)/.059)*ease((1.481-z)/.046)
    radial=unitrow((v-[0.,.021,0.])*[1.,1.,0.])
    skirt=.0
    rng=np.random.default_rng(2841)
    # Fan pleats from the waist to the hem. Vary root, depth, taper and
    # run so the creases do not read as regularly spaced fluting.
    for a in np.arange(19)*2.*np.pi/19:
        axis=a+rng.uniform(-.122,.122)+rng.uniform(-.30,.30)*h
        span=rng.uniform(.061,.147)+.029*free
        angle=u-axis+.032*np.sin(4*u-8*h)
        phi=np.arctan2(np.sin(angle),np.cos(angle))
        skirt=skirt+rng.uniform(.005,.021)*pressure(phi/span)
    skirt+=.0034*np.sin(11*u+.36*np.sin(7*u)+h*5)
    r=(.26+.74*free)*ease((-h-.011)/.018)*skirt
    # A thin compressed band at the belt and short bias gathers above.
    r-=.010*np.exp(-((h-.037)/.039)**2)
    for a in np.arange(22)*2.*np.pi/22.:
        phi=u-a-rng.uniform(-.117,.117)-h*rng.uniform(-3.7,3.7)
        phi+=.021*np.cos(13*h+8*u)
        width=rng.uniform(.064,.144)+np.maximum(h,0)*.28
        x=np.arctan2(np.sin(phi),np.cos(phi))/width
        rise=rng.uniform(.047,.134)
        r+=gathered*rng.uniform(.003,.015)*pressure(x)*np.exp(-((h-.045)/rise)**2)
    # A few long diagonals run inwards from the armpits, leaving the
    # front of the chest softer and more open than the elbow gathers.
    side=np.sin(u)
    armpit=np.exp(-((abs(side)-.86)/.315)**2)
    tension=armpit*ease((h-.048)/.10)*ease((1.431-z)/.067)
    r+=.0085*tension*pressure((h-.076-abs(side)*.195+.020*np.cos(u+2.))/.026)
    r-=.0051*tension*pressure((abs(side)-.843+.35*(z-1.312))/.07)
    r+=.0046*upper_body*np.sin(5*u+12*h+.7*np.cos(3*u))
    r+=.0027*upper_body*np.cos(9*u+6.8*h)
    v+=r[:,:,None]*radial
    v[:,:,2]+=.0064*np.sin(5*u+.6)*gathered*np.exp(-((h-.043)/.05)**2)
    v=neck(v.reshape(-1,3)).reshape(v.shape)
    return np.concatenate((v,v[:,:1]),1)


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
        r=.0025*np.sin(6*a+side+3.1*t)+.0021*np.cos(4*a+5*t)
        for centre,width,skew,scale,phase in (
                (.223,.018,.009,.0031,.2),(.291,.024,-.029,.0043,.54),
                (.351,.021,-.021,.0046,.32),(.418,.027,-.023,.0052,1.38),
                (.474,.019,.017,.0081,1.22),(.532,.025,.029,.0098,.46),
                (.593,.023,.022,.0092,1.24),(.651,.032,.041,.0064,1.65),
                (.753,.031,-.026,.0042,.81)):
            angle=side*a+phase+.39*side
            bias=skew*np.sin(angle)+.008*np.cos(2*angle+7*t)
            r+=scale*pressure((t-centre-bias)/width)*(.74+.37*np.cos(angle-.5))
        r+=.0032*elbow*np.cos(3*a+1.3+13*t)
        radius-=.0055*peak+.0022*np.exp(-((t-.71)/.18)**2)
        out=c+n*(radius+r*ease((t-.087)/.091)*ease((.969-t)/.097))[:,:,None]
        out[:,:,2]-=.009*peak*ease((t-.57)/.23)
        out[:12]=v[:12]
        return out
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
    h=.0043+.0012*np.sin(12.*a)+.00064*np.cos(31.*a)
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
    wave=.0013*np.sin(7*a+side)+.0011*np.cos(11*a)
    def rows(offset,radius):
        length=np.array(offset)[:,None]+.88*wave
        width=np.array(radius)[:,None]+wave
        return centre+axis*length[:,:,None]+n*width[:,:,None]
    linen=rows([-.004,-.005,-.004,-.002,.003,.011,.023],
               [.025,.037,.040,.041,.041,.0395,.038])
    dye=suit.cut.cream[None,None,:]*np.array([.47,.73,.87,.82,.73,.62,.41])[:,None,None]
    suit.sheet('Linen',linen[:,:-1],W[5,:-1],dye,scale=.224,tag='linen cuffs')
    stitches(suit,linen[4],W[5],n,suit.cut.cream,'cuff seams',stride=2)
    # The wool turns in and down. Keep its edge separate from the linen.
    lip=rows([.009,.0065,.006,.007,.009,.012], [.038,.041,.043,.044,.045,.0455])
    outer=np.concatenate([lip,V[12:]])
    weights=np.concatenate([W[8:9].repeat(len(lip),axis=0),W[12:]])
    tone=.92+.039*np.sin(5*a+side+.09*np.arange(len(outer))[:,None])
    tone[:6]*=np.array([.52,.69,.86,1.14,.94,.87])[:,None]
    tint=suit.dye*tone[:,:,None]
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
    # Let cast shadows describe the folds rather than painting in the
    # previous pattern's relief. Darken the underside of the overhang.
    c=.41*c+.59*suit.dye*.926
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
    fit_belt(suit)
    low_boot(suit)
