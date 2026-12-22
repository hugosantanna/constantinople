"""Close-up garment features on the Regia working tunic. Dimensions in metres."""
import numpy as np
from scipy.interpolate import CubicSpline
from motion import ease
from figure import unitrow
from tailor import normals
from footwear import low_boot


def gathers(suit):
    # One continuous warp keeps lining, turned edges and thread together.
    waist=suit.a.joint('pelvis')[2]+(.148+suit.cut.waist)*suit.k
    def shape(v):
        x,y,z=v.T
        height=z-waist
        a=np.arctan2(x,y-.022)
        radial=unitrow(np.stack([x,y-.022,z*0.],1))
        under=np.exp(-((height+.21)/.203)**2)*ease((-height-.028)/.05)
        chest=ease((height-.016)/.041)*ease((.388-height)/.153)
        slack=np.exp(-((height-.083)/.074)**2)
        placket=ease(abs(x)/.06)+ease((-y+.043)/.14)
        bias=height+.031*np.sin(a*2+.61)-.017*np.sin(a*4.+13.*height)
        pinch=1.-np.abs(np.cos(11.*a+.52*np.sin(a*5.)+6.*height))
        r=.0049*under*(.36-pinch+.61*np.sin(16*a+np.cos(7*a)+height*6.2))
        r+=np.minimum(1.,placket)*chest*(
            .0062*np.sin(72.*bias+.52*np.sin(7.*a))*(.42+slack)+
            .0043*np.cos(98.*bias-2.*np.sin(a*3.))*(.51+slack)+
            .0052*np.sin(11.*a+4.*np.sin(a*2.)-height*17.)+
            .0023*np.cos(23.*a+height*29.)-.0043*pinch)
        # The reference has a low round neck and a short folded linen edge.
        yoke=ease((height-.286)/.102)*ease((.183-np.abs(x))/.084)
        delta=(r*(.63-.27*chest+.23*slack))[:,None]*radial
        delta[:,0]+=yoke*x*.25
        delta[:,1]+=yoke*(y-.026)*.084
        delta[:,2]-=yoke*(.027+.0028*np.cos(2.*a)+.0018*np.sin(6.*a+1.43)+.00078*np.cos(16.*a))
        slope=ease((.91-np.cos(a))/.91)
        delta[:,2]+=yoke*(.005+.019*slope)
        shoulder=ease((height-.267)/.103)*ease((.237-abs(x))/.157)
        delta[:,2]+=.009*shoulder*ease((abs(x)-.068)/.061)
        delta[:,2]+=.0055*np.sin(4.*a+.84)*slack*chest
        return v+delta
    return shape


def sleeves(side):
    def shape(v):
        # Model off-grain folds in the flattened sleeve before posing.
        h,w,_=v.shape
        c=v[:,:-1].mean(1,keepdims=True)
        n=unitrow((v-c).reshape(-1,3)).reshape(v.shape)
        t=np.linspace(0.,1.,h)[:,None]
        a=np.linspace(0.,np.pi*2,w)[None,:]
        bunch=np.exp(-((t-.505)/.17)**2)
        lower=np.exp(-((t-.305)/.112)**2)
        peak=np.exp(-((t-.831)/.173)**2)
        stress=.043*np.sin(a+side*1.82)+.021*np.cos(2.*a+9.*t+side)
        shirr=np.sin((t+stress)*74.+np.sin(5.*a+side))
        fine=np.cos((t-stress)*112.+1.1*np.sin(a*3.))
        wave=.0033*np.sin(8.*a+np.sin(7.*t+side)+2.1*t)
        wave+=(.0041*shirr+.0029*fine)*(.84*bunch+lower+.48*peak+.28)
        wave+=.0045*np.sin(5.*a+4.*t+5.*stress)
        wave*=ease((t-.21)/.08)*ease((.92-t)/.19)*(.117+.47*bunch+.188*lower)
        wave-=.009*peak+.005*np.exp(-((t-.606)/.183)**2)
        out=v+n*wave[:,:,None]
        out[:,:,2]-=.008*peak*ease((t-.57)/.23)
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
    suit.sheet('Homespun',edges,weights[-1,:-1],shade,tag='inner facing')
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


def finish(suit):
    # Omit the stiff oversleeve. Keep the linen and madder wrist binding.
    trunk=suit.pieces['tunic'][0]
    warp=gathers(suit)
    for tag in ('collar','opening','braid'):
        for i in suit.pieces[tag]:
            mat,v,w,uv,f,col,n=suit.buffers[i]
            suit.buffers[i]=(mat,warp(v),w,uv,f,col,n)
    refine(suit,trunk,104,lambda v:warp(v.reshape(-1,3)).reshape(v.shape))
    for j,i in enumerate(suit.pieces['sleeves']):
        refine(suit,i,36,sleeves(1-2*j))
    roll_linen(suit)
    thread(suit)
    low_boot(suit)
