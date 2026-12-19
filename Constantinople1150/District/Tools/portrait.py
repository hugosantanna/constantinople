"""Close-range complexion and subtle facial movement for the bakery.
The wrinkle and pigment charts are drawn in millimetres on the rest mesh.
The cost at runtime is one additional UV pair on the five detailed meshes.
"""
from tailor import *
from finishes import writeimage,noise

# Two charts, baked once. Forehead at the top, chin at the bottom. Field
# falls to neutral on the rim so that hands can still share the skin shader.
@lru_cache(None)
def complexion():
    n=1024
    rnd=np.random.default_rng(175286)
    v,u=np.mgrid[0:n,0:n].astype('f')/n
    x=(u-.5)*194.;z=(.358-v)*194.
    a=np.abs(x)
    warp=noise(n,16,rnd)
    fold=noise(n,32,rnd)
    varied=noise(n,64,rnd)
    fine=noise(n,256,rnd)
    close=rnd.standard_normal((n,n),dtype='f')
    b=a+.44*warp+.143*varied+.308*np.sin(.11*x+.05*z)
    h=z+.34*warp+.17*fold+.133*varied+.51*np.sin(.085*x-.061*z)
    region=ease((.466-abs(u-.5))/.169)*ease((.472-abs(v-.5))/.16)
    def spot(xx,zz,w,d):
        return np.exp(-((b-xx)/w)**2-((h-zz)/d)**2)
    # Nasolabial furrow, alar crease and return under the lower lip.
    k=ease((-h-29.)/44.)
    smile=np.exp(-((b-(14.1+13.4*k**.653+.94*np.sin(6.4*k)))/(1.68+.44*k))**2)
    smile*=ease((-h-27.)/11.)*ease((h+75.)/26.)
    wing=spot(14.7,-35.,2.4,4.8)
    chin=spot(1.,-80.,16.,3.1)
    philtrum=spot(.0,-51.,2.,5.)
    # Lids bend around the orbit. The finest lines catch only grazing light.
    c=(b-31.)/14.6
    side=ease((b-14.)/9.)*ease((51.-b)/11.)
    lid=side*np.exp(-((h-6.2+5.1*c*c)/1.16)**2)
    orbit=side*np.exp(-((h+10.93-5.19*c*c)/1.41)**2)
    tear=spot(23.,-10.1,5.2,5.91)
    crow=np.zeros_like(v)
    for slope,j in ((-.68,-2.1),(-.17,-1.75),(.46,-1.)):
        crow+=np.exp(-((h-j-(b-43.3)*slope)/.61)**2)*spot(48.,-2.,5.6,7.)
    brow=np.exp(-((h-17.2+2.06*c*c)/3.17)**2)*ease((b-11.)/7.)*ease((56.-b)/14.)
    rows=sum(.66*np.exp(-((h-t-1.64*np.cos(.16*x))/.79)**2)*spot(14.,t,24.,11.) for t in (29.8,37.5,44.2))
    frown=spot(4.,15.2,1.31,7.8)
    border=spot(21.4,-66.4,2.8,2.6)
    split=np.exp(-((z+65.8-.78*np.sin(.19*a)+.101*varied)/.806)**2)*ease((24.-b)/8.)
    flecks=np.maximum(.0,(varied+.27*fine+.11*close-1.031))**1.44
    cheek=spot(42.,-24.,20.,16.)
    nose=spot(2.,-32.,11.,13.)
    freckles=cheek+spot(11.,-15.,16.,10.)+.18
    # Separate reflected colour, circulation and micro-roughness. These
    # are variations of the resident's own albedo, never an extra decal.
    relief=.86*smile+.74*lid+.71*orbit+.55*wing+.39*rows+.4*crow+.49*chin+.48*frown+.85*border
    density=.119*relief+.173*tear+.237*brow+.338*split+.048*philtrum
    density+=.121*flecks*freckles+.086*spot(37.,-8.,16.,6.8)+.082*spot(9.,-41.,9.,3.)
    density+=.023*warp+.031*varied+.024*fine+.023*close
    flush=.159*cheek+.136*nose+.173*spot(2.,-63.9,17.,5.63)+.017*varied+.016*fine+.052*flecks*freckles
    smooth=.267*nose+.24*spot(3.,-67.,19.,6.7)+.126*spot(0.,18.,34.,21.)-.155*relief
    writeimage(TEXTURES/'Expression_M.png',np.dstack((.14+density*region,.19+flush*region,.42+smooth*region))*255.)
    # On the model's face UV0, +U points to the chin and +V to the
    # visitor's right. Resolve the two slopes in that tangent frame.
    sag=(-1.87*relief-.16*split+.25*warp+.169*varied+.046*close)*region
    nx=.721*(np.roll(sag,1,0)-np.roll(sag,-1,0))
    ny=.721*(np.roll(sag,-1,1)-np.roll(sag,1,1))
    slopes=np.stack([nx,ny,np.ones_like(v)],axis=-1)
    writeimage(TEXTURES/'Expression_N.png',127.5+unitrow(slopes)*127.5)

def dress(o,add):
    complexion()
    h=o.rig
    head=h.b['head']
    keys=['crease_l','crease_r','cheek_l','cheek_r','brow_l','brow_r','chin']
    add(o,keys)
    for key in keys:
        i=h.b[key]
        h.P[i]=head;h.H[i]=h.H[head];h.offsets[i]=0.
    centre=np.mean(o.a.eye,axis=0)
    def weights(V,W,upper=False):
        x,y,z=((V-centre)*1000./o.k).T
        side=ease((y+9.)/25.)
        for s,g in LR:
            a=x*g
            def bump(x0,z0,w,r):
                return np.exp(-((a-x0)/w)**2-((z-z0)/r)**2)*side
            W=between(W,h.weight('brow'+s),ease((z-5.)/8.)*bump(26.,17.,24.,13.))
            W=between(W,h.weight('cheek'+s),bump(38.,-29.,19.,18.)+.219*bump(31.,-8.9,13.,4.6))
            W=between(W,h.weight('crease'+s),bump(23.,-67.,15.3,15.4))
        if upper:return W
        # Keep the chin out of the lip corners. The beard and lower lip
        # share the jaw's motion. Upper-lip whiskers follow the smile.
        lower=ease((-z-68.1)/3.8)*np.exp(-(x/21.9)**2-((z+78.)/26.)**2)*side
        return between(W,h.weight('chin'),lower)
    for i in o.pieces['visible']+o.pieces['brows']+o.pieces['beard']+o.pieces['moust']:
        mat,V,W,T,F,C,N=o.buffers[i]
        W=weights(V,W,i in o.pieces['moust'])
        if mat==o.skin:
            # Small, asymmetric shift at rest. A hint of wear by the nose
            # and over the knuckles drops the specular highlight away.
            x,y,z=((V-centre)*1000./o.k).T
            back=ease((y+7.)/32.)
            D=np.exp(-((abs(x)-26.)/16.)**2-((z+44.)/24.)**2)*back
            V=V.copy()
            V[:,1]+=.00238*D
            V[:,2]+=.00047*np.cos(x*.073)*back-.00122*D
            mask=(abs(x)>170.)& (z<-201.)
            C=C.copy()
            C[mask]*=np.array([.904,.823,.799])
        o.buffers[i]=(mat,V,W,T,F,C,N)
    # Softer, irregular brows. Individual fibres emerge between darker roots.
    for i in o.pieces['brows']:
        mat,V,W,T,F,C,N=o.buffers[i]
        f=.68 if len(V)>50 else 1.3
        mid=V.reshape(15,-1,3).mean(1) if len(V)>50 else None
        if mid is not None:V=(mid[:,None,:]+.757*(V.reshape(15,-1,3)-mid[:,None,:])).reshape(-1,3)
        o.buffers[i]=(mat,V,W,T,F,C*f+color(0x1e130d),N)
    hairline(o)
    if o.name=='BreadSeller':
        for i,(s,g) in enumerate(LR):
            O=o.a.eye[i];w=h.weight('head')
            rng=o.rng
            for j in range(47):
                u=rng.uniform(.019,.946)
                r=np.linspace(0.,1.,4)
                x=-.017+.0418*u+.0048*r
                z=.0144+.00469*np.sin(pi*u)-.00297*u+rng.uniform(-.0016,.0008)
                z=z+(.00442-.00341*u)*r
                points=O+o.k*np.column_stack((g*x,0.*x+.09,z))
                points[:,1]+=-o.cast(points,[0.,-1.,0.])+.00026+.00035*np.sin(pi*r)
                o.tube('Lock',points,weights(points,w),[.000098,.000249,.000198,.000038],
                       color(0x513423)*rng.uniform(.42,1.63),3,tag='brows')
            for j in range(34):
                u=.084+.894*j/34.+rng.uniform(-.01,.01)
                d=np.linspace(0.,1.,4)
                x=-.0103+.02285*u
                z=-.00066+.00361*np.sin(pi*u)+.00097*u
                y=np.sqrt(.0163**2-x*x-(z+.0027)**2)+.0005
                a=.0028+rng.uniform(.0,.0021)
                strand=np.stack([g*(x+.0019*u*d),y+a*d,z+.0018*d**2-.0009*d],-1)
                w=between(h.weight('head'),h.weight('lid'+s),.413+.546*sin(pi*u))
                o.tube('Lock',O+strand*o.k,w,[.00011,.000189,.000134,.000014],color(0x352118),3,tag='lashes')
    # A darker iris rim and two tiny uneven corneal reflections.
    for i,idx in enumerate(o.pieces['eyes'][:4:2]):
        mat,V,W,T,F,C,N=o.buffers[idx]
        O=o.a.eye[i];s,g=LR[i]
        q=(V-O)/o.k
        C=C.copy()
        C[q[:,1]>.0144]*=.74
        C[q[:,1]<=.0144]*=.843
        o.buffers[idx]=(mat,V,W,T,F,C,N)
        o.bead('Iris',O+np.array([-.00121,.01699,-.00215])*o.k,'globe'+s,
               [.00058,.00034,.00044],0xfdf5de,n=9,m=5,tag='sheen')

def finish_skin(o):
    old=o.skin
    assert old.startswith('Portrait')
    key=old+('_Merchant_Near' if o.name=='BreadSeller' else '_Near')
    pigment={'BreadSeller':[.947,.824,.783],'OvenHand':[.63,.521,.463],
             'Kneader':[.701,.572,.54],'BreadBuyer':[.741,.633,.6],'Wayfarer':[.828,.746,.708]}[o.name]
    surfaces[key]=dict(surfaces[old],face=True,relief=True,color=pigment,rough=.902)
    for i,(mat,V,W,T,F,C,N) in enumerate(o.buffers):
        if mat==old:o.buffers[i]=(key,V,W,T,F,C,N)
    o.skin=key


def expression(p,t,kind):
    """Subtle coordinated facial action, in local metres.
    Change gaze just before turning the head. Keep lip corners closed.
    """
    if 'chin' not in p.rig.b:return
    u=t*tau
    def step(lo,hi):
        return ease((t-lo)/(hi-lo))
    def beat(a,b,c,d):
        return step(a,b)-step(c,d)
    offer=kind=='sale'
    wait=kind=='waiting'
    b=0.
    if offer:
        smile=.271+.842*beat(.292,.354,.464,.541)+.47*beat(.563,.612,.658,.693)+.347*beat(.835,.932,.962,1.)
        up=.12+.82*beat(.259,.35,.392,.431)+.625*beat(.548,.602,.639,.682)
        b=beat(.092,.099,.101,.115)+beat(.415,.423,.424,.441)+beat(.806,.814,.816,.829)
        # A high glance meets the customer. The eye leads by several
        # frames as the near hand goes to the coin and the basket.
        drop=beat(.009,.032,.264,.294)
        money=beat(.653,.682,.819,.848)
        off=beat(.461,.492,.518,.563)
        yaw=-9.2*drop*(1.-step(.171,.241))+3.6*money+3.6*off
        pitch=5.3-14.7*drop-14.1*money-9.7*off
    elif wait:
        smile=.25+.238*beat(.08,.183,.26,.35)+.34*beat(.67,.773,.864,.986)
        up=.19+.576*beat(.543,.672,.753,.848)
        yaw=1.7*sin(3*u-.471)
        pitch=3.14-9.31*beat(.236,.312,.461,.61)
        b=beat(.268,.284,.287,.309)+beat(.734,.75,.753,.78)
    else:
        smile=.177+.147*sin(2.*u+.371)
        up=.242+.11*sin(3.*u-1.114)
        # Preserve the separate blink tracks on the dough and peel clips.
        yaw=1.72*sin(3.*u-.413)
        pitch=-2.67+1.46*sin(2.*u-.51)
    jaw=.62+.29*sin(3*u)+.24*cos(u+.923)
    for s,g in LR:
        k=p.rig.k
        half=smile*(1.+g*.134)
        p.bone('crease'+s,delta=k*np.array([.00265*g,-.00167,.00599])*half)
        p.bone('cheek'+s,delta=k*np.array([.00093*g,.00124,.00289])*half)
        p.bone('brow'+s,delta=k*np.array([.00031*g,.00019,.0032])*(up*(1.+.214*g)+.148*sin(u+.5*g)))
        p.bone('globe'+s,angle(yaw+g*1.61+.63*sin(4.*u))@angle(pitch,'X'))
        if offer or wait:p.bone('lid'+s,angle(-34.61*b-2.03*smile-.146*max(0.,-pitch),'X'))
    p.bone('chin',delta=p.rig.k*np.array([-.00021*sin(3.*u),-.00043,-.00083])*jaw)

def hairline(o):
    # The fitted veil leaves only the first few swept strands visible.
    # Pull a folded band just beneath it, following the actual forehead.
    if o.name!='BreadSeller' or not o.pieces.get('veil') or not o.pieces.get('pin'):return
    k=o.k
    pole=np.mean(o.a.eye,axis=0)
    i=o.pieces['cap'][0]
    mat,V,W,T,F,C,N=o.buffers[i]
    arr=V.copy()
    front=ease((V[:,1]-pole[1]+.004*k)/(.031*k))
    arr[:,1]-=.0047*k*front
    o.buffers[i]=(mat,arr,W,T,F,C,N)
    r=np.linspace(-1.,1.,87)
    def fit(x,z,offset):
        u=pole+np.stack([x,0.*x+.142,z],axis=-1)*k
        u[:,1]+=offset*k-o.cast(u,[0.,-1.,0.])
        return u
    def level(x):
        return .0523-.0138*(abs(x)/.057)**2.3+.0011*np.sin(x*118.)+.00144*np.cos(x*73.)
    u=r*.0633
    strips=np.linspace(0.,1.,9)
    p=np.stack([fit(u,level(u)+.0286*v,.00355+sin(v*pi)*.00323) for v in strips])
    # Bias-cut dark under-veil with the seam tucked upward.
    tone=color(0x74523c)*(.92+.18*np.sin(u*312.))[:,None]
    o.sheet('Homespun',p,'head',tone,scale=.237,cyclic=False,tag='headband')
    o.tube('Brocade',p[0],'head',.00117,0xb28a59,6,tag='headband')
    for j in range(96):
        x0=o.rng.uniform(-.053,.053)
        sign=-1. if x0<-.008 else 1.
        t=np.linspace(0.,1.,6)
        x=x0+sign*(.0063*t+.0024*np.sin(4.*t))
        h0=o.rng.uniform(.0029,.0064)
        z=level(x)-h0*(1.-t)**1.56+.0013*t
        c=o.rng.uniform(.77,1.427)
        strand=fit(x,z,.00041+.00126*np.sin(t*pi))
        o.tube('Lock',strand,'head',np.linspace(.000053,.00053,6),color(0x805535)*c,4,tag='fringe')
    # A few fine loops at the temple and two fraying threads on the rim.
    for s,g in LR:
        for j in range(8):
            t=np.linspace(0.,1.,12)
            x=g*(.05634+.0064*t+.00063*j+.00173*np.sin(6.24*t+j*.29))
            z=.0346-(.032+.0053*cos(j))*t
            points=fit(x,z,.00061+.00236*np.sin(pi*t))
            o.tube('Lock',points,'head',np.linspace(.00058,.00006,len(t)),color(0x533723),4,tag='fringe')
    # Worn edge around an inset on the clasp.
    idx=o.pieces['pin'][0]
    # Fasten the back to a real point on the crossed veil. Rotate
    # both inset and beading in the same tangent plane as the clasp.
    cloth,points,ww,uv,faces,cols,normals_=o.buffers[o.pieces['veil'][5]]
    link=46*5+31
    P=points[link]
    axis=unitrow(normals_[link]*[1.13,1.,.721])
    ax=unitrow(np.cross(axis,[0.,0.,1.]))
    turn=np.column_stack([ax,axis,np.cross(ax,axis)])
    weight=ww[link]
    centre=P+.0095*axis
    prev=len(o.pieces['pin'])
    def mount(entries):
        for slot in entries:
            m,V,W,T,F,C,N=o.buffers[slot]
            V=centre+(V-P)@turn.T
            W=np.broadcast_to(weight,W.shape)
            o.buffers[slot]=(m,V,W,T,F,C,N@turn.T)
    mount(o.pieces['pin'])
    for j,(r,w,shade) in enumerate([(.0246,.00179,0xb58548),(.0152,.00232,0x7a502a)]):
        t=np.linspace(0.,tau,29)
        f=P+np.stack([r*np.cos(t),np.full_like(t,.006+j*.002),r*np.sin(t)],axis=-1)*k
        o.tube('CopperThin',f,'spine_03',w*k,shade,6,tag='pin')
    for j in range(13):
        t=tau*j/13
        o.bead('CopperThin',P+k*np.array([.0205*cos(t),.0071,.0205*sin(t)]),
              'spine_03',k*np.array([.00158,.0017,.00158]),0xdab065,7,5,tag='pin')
    mount(o.pieces['pin'][prev:])
