"""Finished-grade function and 4096 px ground composite. All values in local metres; see inputs/Dimensions.json."""
import os, csv, json, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(os.path.join(HERE,'inputs','Dimensions.json')))
G=np.zeros((59,65))
for r in list(csv.reader(open(os.path.join(HERE,'inputs','Ground.csv'))))[1:]: G[round(float(r[1])*2),round(float(r[0])*2)]=float(r[2])
def raw(x,y):
    x=np.clip(np.asarray(x,float),0,32)*2;y=np.clip(np.asarray(y,float),0,29)*2; i=np.minimum(x.astype(int),63);j=np.minimum(y.astype(int),57); a=x-i;b=y-j
    return (G[j,i]*(1-a)+G[j,i+1]*a)*(1-b)+(G[j+1,i]*(1-a)+G[j+1,i+1]*a)*b
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def dline(x,y,P):
    d=np.full(np.shape(x),1e9,np.float32)
    for p,q in zip(P,P[1:]):
        dx,dy=q[0]-p[0],q[1]-p[1]; t=np.clip(((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy),0,1); d=np.minimum(d,np.hypot(x-p[0]-t*dx,y-p[1]-t*dy))
    return d
def drect(x,y,r): return np.hypot(np.maximum(np.maximum(r[0]-x,x-r[2]),0),np.maximum(np.maximum(r[1]-y,y-r[3]),0))
C=D['circulation']; THROUGH=[p[:2] for p in C['through']['source_XYZ']]; LANE_EXT=[(15.6,-34.),(15.9,-7.)]+[tuple(p) for p in THROUGH]+[(17.5,38.),(14.,52.)]; FOOT=C['foot_lane']['centre_XY']; SPUR=C['foot_lane']['trough_spur_XY']; STOP=C['water_stop']['centre_XY']
CLINK=[(k,np.array(v['finished_XYZ'],float)) for k,v in C['threshold_links'].items()]; WORK=tuple(D['planting']['pockets']['open_work_area_xyxy']); HERBS=[D['planting']['pockets'][k] for k in('lower_herbs_XY','upper_herbs_XY')]; DRAINS=[np.array(c['source_XYZ'],float)[:,:2] for c in D['water_management']['channels']]
# --- turned cottages. One rigid transform per house: new = pivot_v2 + Rz(yaw)*(old - pivot_v1)
COT={}
for k in ('C1','C2','C3'):
    f=D['features'][k]; a=math.radians(f['yaw_deg']); COT[k]=dict(rect=tuple(f['source_xyxy']),z0=f['source_base_Z'],z=f['base_Z'],yaw=a,p1=np.array(f['pivot_v1_XYZ']),p2=np.array(f['pivot_v2_XYZ']),c=math.cos(a),s=math.sin(a),ridge=D['cottages']['ridge_above_floor'][int(k[1])-1])
def tolocal(k,x,y):
    q=COT[k]; dx=np.asarray(x,float)-q['p2'][0]; dy=np.asarray(y,float)-q['p2'][1]; return q['p1'][0]+q['c']*dx+q['s']*dy, q['p1'][1]-q['s']*dx+q['c']*dy
def toworld(k,x,y):
    q=COT[k]; dx=x-q['p1'][0]; dy=y-q['p1'][1]; return q['p2'][0]+q['c']*dx-q['s']*dy, q['p2'][1]+q['s']*dx+q['c']*dy
def dcot(k,x,y): return drect(*tolocal(k,x,y),COT[k]['rect'])
def dwalls(x,y): return np.min([drect(x,y,r) for r in BUILD]+[dcot(k,x,y) for k in COT],axis=0)
def roof_z(x,y,m=.12):
    """Tile crown height over the turned cottages, -9 elsewhere."""
    o=np.full(np.shape(x),-9.)
    for k,q in COT.items():
        u,v=tolocal(k,x,y); x0,y0,x1,y1=q['rect']; h=(y1-y0)/2; sl=(q['ridge']-2.74)/(h+.36); c=np.minimum(v-y0,y1-v)+.36; o=np.where((u>x0-.36-m)&(u<x1+.36+m)&(c>-m),q['z']+2.74+sl*np.maximum(c,0),o)
    return o
def dpoly(x,y,P):
    """Distance to a polygon, zero inside."""
    P=np.array(P,float); ins=np.zeros(np.shape(x),bool)
    for a,b in zip(P,np.roll(P,-1,0)): ins^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/((b[1]-a[1]) or 1e-9)+a[0])
    return np.where(ins,0,dline(x,y,list(P)+[P[0]]))
def ddrain(x,y): return np.min([dline(x,y,P) for P in DRAINS],axis=0)
def along(x,y,P):
    """Distance to a 3D polyline and its height at the nearest point."""
    d=np.full(np.shape(x),1e9); z=np.zeros(np.shape(x))
    for p,q in zip(P,P[1:]):
        e=q[:2]-p[:2]; t=np.clip(((x-p[0])*e[0]+(y-p[1])*e[1])/(e@e),0,1); r=np.hypot(x-p[0]-t*e[0],y-p[1]-t*e[1]); c=r<d; d=np.where(c,r,d); z=np.where(c,p[2]+(q[2]-p[2])*t,z)
    return d,z
BRANCH=C['branch_to_turn']['centre_XY']; TURN=C['turn']['centre_XY']; LEAD=C['lead_horse']['centre_XY']; RAMP=C['lead_horse']['ramp_xyxy']
# (rect, axis, from, to) graded links: villa stair, cool store. Cottage links follow circulation.threshold_links
LINKS=[((18.1,12.2,19.9,15.2),1,-.09,.26),((15.75,22.93,18.,24.43),0,0.,.26)]
def grade(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); z=raw(x,y)
    yard=-.2+(np.clip(y,6.9,15.5)-6.9)*(.16/8.6); d=np.minimum(np.hypot(x-TURN[0],y-TURN[1])-4.5,np.minimum(drect(x,y,(26.6,12,31.,15.5)),drect(x,y,(24.9,6.9,29.4,15.5))))
    w=1-ss(0,.65,d); w=np.maximum(w,(1-ss(1.8,2.6,dline(x,y,BRANCH)))*ss(17.4,20.6,x)); z=z*(1-w)+yard*w
    d=drect(x,y,(8.0,7.95,11.6,9.25)); w=1-ss(0,.6,d); z=z*(1-w)+.12*w
    w=1-ss(0,.45,drect(x,y,(11.95,7.9,12.55,9.3))); z=z*(1-w)+.06*w
    for r,a,b,c in [(RAMP,1,-.04,.26)]+LINKS:
        q=y if a else x; lo,hi=(r[1],r[3]) if a else (r[0],r[2]); t=np.clip((q-lo)/(hi-lo),0,1); e=raw(np.full(np.shape(x),hi),y) if c is None else c; t=1-ss(0,1,1-t) if c is None else t
        w=1-ss(0,.35,drect(x,y,r)); z=z*(1-w)+(b+(e-b)*t)*w
    for k,P in CLINK:      # sill flush at the door, constant fall to the foot lane, feathered beyond 0.60 m each side
        d,t=along(x,y,P); w=1-ss(.60,1.0,d); dw=dcot(k,x,y); z=z*(1-w)+(t-.035*ss(.02,-.0,dw))*w
    return z
BUILD=[(17.7,16.2,31.6,26.35)]; GARDEN=(24,.8,31.5,6.2)
def lane_sd(x,y,stage=False):
    """Signed distance to bare earth (negative inside)."""
    d=dline(x,y,LANE_EXT)-1.95
    for P,w in ((FOOT+[(10.5,36.),(15.,42.)],.76),(SPUR,.47),(STOP,.62),(BRANCH,1.8),(LEAD,1.6)): d=np.minimum(d,dline(x,y,P)-w)
    d=np.minimum(d,np.hypot(x-TURN[0],y-TURN[1])-4.55); d=np.minimum(d,drect(x,y,RAMP)-.05)
    for r,*_ in LINKS: d=np.minimum(d,drect(x,y,r)-.02)
    for k,P in CLINK: d=np.minimum(d,dline(x,y,P[:,:2])-.54)
    d=np.minimum(d,drect(x,y,WORK)-.02)
    return np.minimum(d,drect(x,y,(8.1,7.5,11.6,8.2))-.25)
# --- wear model shared by the mesh, the painted ground and the plants, so all three break in the same places
def wav(x,y,seed,f0,f1,n=9):
    """Smooth deterministic noise from rotated sines, about -1..1."""
    r=np.random.default_rng(seed); o=np.zeros(np.shape(x),np.float32)
    for k in range(n): f=f0*(f1/f0)**(k/(n-1)); a=r.random()*6.283; o=o+np.sin((np.cos(a)*x+np.sin(a)*y)*f+r.random()*6.283+.8*np.sin((np.sin(a)*x-np.cos(a)*y)*f*.6+r.random()*6.283))*(.75+.5*r.random())
    return o/(.62*n**.5*1.6)
def lane_coords(x,y):
    """Distance from the riding centreline, side (-1 left, +1 right)."""
    d=np.full(np.shape(x),1e9,np.float32); sd=np.ones(np.shape(x),np.float32)
    for p,q in zip(LANE_EXT,LANE_EXT[1:]):
        dx,dy=q[0]-p[0],q[1]-p[1]; t=np.clip(((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy),0,1); e=np.hypot(x-p[0]-t*dx,y-p[1]-t*dy); c=e<d; sd=np.where(c,np.where((x-p[0])*dy-(y-p[1])*dx>0,1,-1),sd); d=np.where(c,e,d)
    return d,sd
def edge(x,y):
    """Lane edge after wear: wandering shoulder, never a parallel offset."""
    return lane_sd(x,y)+.17*wav(x,y,301,.55,2.2)+.10*wav(x,y,302,3.,9.)
def rut(x,y):
    """0..1 wheel wear. Centres 0.62 m each side, exact at Y 0 and 29, wandering a few centimetres between."""
    d,s=lane_coords(x,y); b=np.minimum(np.abs(y),np.abs(y-29)); w=ss(0,1.6,b); c=.62+w*(.045*np.sin(.85*y+s*1.3)+.025*np.sin(2.1*y+s)); I=np.clip(.62+.38*np.sin(1.05*y+s*1.9)+.3*np.sin(2.6*y+s*.7),.12,1.); I=.74*(1-w)+I*w
    calm=1-.62*ss(3.5,6.5,y)*(1-ss(13.5,17,y)); R=np.exp(-((d-c)/(.115+.02*np.sin(1.7*y+s)))**2)*I*calm
    e=dline(x,y,BRANCH); turn=np.hypot(x-TURN[0],y-TURN[1]); br=ss(1.2,2.6,d)*ss(4.6,3.2,turn)*np.clip(.55+.45*np.sin(1.3*x+.6*y),.05,1)   # fainter cart wear turning off to the yard
    return np.maximum(R,.55*br*np.exp(-((e-.62-.04*np.sin(1.1*x))/.13)**2))
def crown(x,y):
    """0..1 centre growth. Present on the quiet lane, thinning to nothing where paths spread at spring and farm."""
    d,_=lane_coords(x,y); quiet=np.maximum(1-ss(2.2,5.4,y),ss(15.6,19.,y)); half=.30+.09*wav(x,y,311,1.,4.); run=ss(-.45,.30,wav(x,y,312,.7,2.6)+.12); return ss(.10,-.14,d-half+.05*wav(x,y,313,8.,22.))*run*quiet
def micro(x,y):
    """Millimetre relief added to the finished grade. Zero on all four plot edges and beside built work."""
    x=np.asarray(x,float);y=np.asarray(y,float); t=np.minimum(np.minimum(x,32-x),np.minimum(y,29-y)); k=ss(0,.5,t); sd=edge(x,y); inl=ss(.12,-.25,sd)
    k=k*ss(.02,.5,dwalls(x,y))*ss(.10,.40,ddrain(x,y))
    for r in [(8.1,8.,11.6,9.2),RAMP,(11.5,7.8,12.7,9.4),GARDEN]+[l[0] for l in LINKS]: k=k*ss(.02,.5,drect(x,y,r))
    z=-.0140*rut(x,y)*inl+.010*crown(x,y)-.006*inl+.010*np.exp(-((sd-.05)/.16)**2)*(.6+.4*wav(x,y,321,1.5,5.))+.0045*wav(x,y,322,1.2,5.)
    return z*k
def surface(x,y): return grade(x,y)+micro(x,y)
def meshed(x,y): return surface(x,y)-.095*ss(.21,.12,ddrain(x,y))   # ground sheet drops under the stone channels
SHADE=(9.7,17.2,5.6)
# --- woodland border strips (inputs/border, baked by the woodland artist's border.py). sRGB encoded, unlit base colour.
def strip(name):
    import bpy
    im=bpy.data.images.load(os.path.join(HERE,'inputs','border',f'Border_{name}_BaseColor_sRGB.png')); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)[...,:3]   # row 0 = lowest Y
lin=lambda c: np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4).astype(np.float32)
enc=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055).astype(np.float32)
def gblur(a,s,ax):
    if s<.6: return a
    k=int(3*s)+1; q=np.exp(-.5*(np.arange(-k,k+1)/s)**2); q/=q.sum(); n=a.shape[ax]; p=[(0,0)]*a.ndim; p[ax]=(k,k); b=np.pad(a,p,mode='edge'); c=np.cumsum(b,0) if 0 else b
    f=np.fft.rfft(b,axis=ax,n=b.shape[ax]+2*k); sh=[1]*a.ndim; sh[ax]=-1; r=np.fft.irfft(f*np.fft.rfft(q,n=b.shape[ax]+2*k).reshape(sh),axis=ax,n=b.shape[ax]+2*k); ix=[slice(None)]*a.ndim; ix[ax]=slice(2*k,2*k+n); return r[tuple(ix)].astype(np.float32)
def pick(S_,fx,fy):
    h,w=S_.shape[:2]; return S_[np.clip((fy*h).astype(int),0,h-1),np.clip((fx*w).astype(int),0,w-1)]
def meet_woods(bc,X,Y,sd,rough):
    """Carry the woodland colour across all four edges: a broad tonal drift, then the last hand's width continues the wood's own pixels, mirrored."""
    n=bc.shape[0]; px=n/32.; L=lin(bc); d0=np.stack([Y,29-Y,X,32-X]); names=['South_Y-1_to_0','North_Y29_to_30','West_X-1_to_0','East_X32_to_33']; W=[];R=[];rep={}
    G=gblur(gblur(L[::8,::8],.45*px/8,0),.45*px/8,1)
    for i,nm in enumerate(names):
        T=lin(strip(nm)); d=np.maximum(d0[i],0); hz=i<2
        if hz: row=(T[-T.shape[0]//2:] if i==0 else T[:T.shape[0]//2]).mean(0); row=gblur(row,.30*len(row)/32,0); t=row[np.clip((X/32*len(row)).astype(int),0,len(row)-1)]; j=int(np.argmin(np.abs(Y[::8,0]-(.25 if i==0 else 28.75)))); own=G[j]; o=own[np.clip((X*px/8).astype(int),0,len(own)-1)]
        else: row=(T[:,T.shape[1]//2:] if i==2 else T[:,:T.shape[1]//2]).mean(1); row=gblur(row,.30*len(row)/29,0); t=row[np.clip((Y/29*len(row)).astype(int),0,len(row)-1)]; j=int(np.argmin(np.abs(X[0,::8]-(.25 if i==2 else 31.75)))); own=G[:,j]; o=own[np.clip(((Y[0,0]-Y)*px/8).astype(int),0,len(own)-1)]
        reach=np.where(sd<.1,5.,2.6) if hz else 2.0; reach=reach*(1+.30*rough); w=(1-ss(0,1,d/np.maximum(reach,.6))).astype(np.float32); W.append(w); R.append(np.log(np.clip(t/np.maximum(o,1e-4),.2,3.)).astype(np.float32))
    s=np.maximum(sum(W),1.); L=L*np.exp(sum(w[...,None]*r for w,r in zip(W,R))/s[...,None]); near=np.zeros(X.shape,np.float32); fine=np.zeros_like(L)
    for i,nm in enumerate(names):
        T=lin(strip(nm)); d=np.clip(d0[i],0,1); c=pick(T,X/32,1-d) if i==0 else pick(T,X/32,d) if i==1 else pick(T,1-d,Y/29) if i==2 else pick(T,d,Y/29)
        w=(1-ss(.06,.62,d*(1+.45*rough))).astype(np.float32); fine+=c*w[...,None]; near+=w
    k=np.minimum(near,1.); L=L*(1-k[...,None])+fine/np.maximum(near,1e-4)[...,None]*k[...,None]; return enc(L),1-k
TONE_EARTH=(.93,.90,.86); TONE_TURF=(.93,.94,.88)   # one place to pull the farm loam and turf toward the neighbouring woodland floor
def composite(out,name='Ground',n=4096,ox=0.,oy=0.):
    """32 x 32 m painted ground from bank-local (ox,oy)."""
    from textures import earth_arrays,turf_arrays,noise,mix,png,u8,normal,C as RGB
    S=32.; q_=1024//(n//8); e,eh=earth_arrays(1024); t,th=turf_arrays(1024); t=t*RGB(1.03,.94,.98); rep=lambda a: np.tile(a[::q_,::q_],(8,8)+((1,) if a.ndim==3 else ()))
    e,eh,t,th=map(rep,(e,eh,t,th)); ax=(np.arange(n)+.5)/n*S; X,Y=np.meshgrid((ax+ox).astype(np.float32),(ax[::-1]+oy).astype(np.float32)); a=noise(n,2.1,201,3); b=noise(n,1.3,202,20); c=noise(n,2.8,203,1); g_=noise(n,.7,204,150,700)
    sd=edge(X,Y).astype(np.float32); R=rut(X,Y).astype(np.float32); K=crown(X,Y).astype(np.float32)
    clump=wav(X,Y,331,1.6,7.).astype(np.float32)          # same field drives plant clumps
    m=ss(.34,-.30,sd+.13*clump+.10*b+.05*g_).astype(np.float32); m=m*(1-.88*ss(.18,.80,K+.22*b+.15*g_))
    g=mix(t*(1+.07*c)[...,None],RGB(.52,.45,.27)*np.ones(3,np.float32),.35*ss(.7,2.2,a)); g=g*(1-.13*ss(.2,1.4,clump))[...,None]
    tram=ss(1.0,.05,sd+.16*b)*(.70+.25*np.clip(a,-1,1)); g=mix(g,mix(RGB(.60,.52,.335)*np.ones(3,np.float32),e*RGB(.93,.92,.88),ss(-.4,1.,b+.5*g_)),np.clip(tram,0,.9))   # trampled shoulder: loam seen between flattened blades
    e=e*(1+.07*c+.04*a)[...,None]; dust=ss(.3,1.7,-a+.4*b); e=mix(e,RGB(.76,.655,.49),.30*dust*(1-R)); pack=mix(e,RGB(.56,.44,.315)*np.ones(3,np.float32),.45*np.ones(X.shape,np.float32)); e=mix(e,pack*(1+.06*g_)[...,None],R); e=e*(1-.20*R)[...,None]; rim=np.clip(rut(X+.17,Y)+rut(X-.17,Y)-1.3*R,0,1).astype(np.float32); e=e*(1+.10*rim)[...,None]; crumb=ss(.9,1.7,g_+.6*b)*np.exp(-((sd+.05)/.28)**2); e=mix(e,RGB(.50,.385,.255),.55*crumb)
    r=np.random.default_rng(7); px=n/S; h=eh*m+th*(1-m)-.007*R*m+.004*crumb*m+.0016*g_*m
    # embedded grit in drifts: thickest on rut rims, shoulders and the wet spring apron
    dens=.18+.5*ss(.2,1.2,wav(X[::16,::16],Y[::16,::16],341,1.2,6.))+.35*np.exp(-((sd[::16,::16]+.1)/.3)**2)+.35*np.exp(-(drect(X[::16,::16],Y[::16,::16],(8.4,7.4,12.4,9.2))/.8)**2)
    bc=mix(g,e,m)
    for _ in range(int(60000*(n/4096)**2)):
        cx,cy=r.integers(8,n-8,2)
        if m[cy,cx]<.35 or r.random()>dens[cy//16,cx//16]: continue
        w=r.uniform(.9,2.0)+(r.random()<.10)*r.uniform(1,3.); k=int(w+2); yy,xx=np.mgrid[-k:k+1,-k:k+1]; an=r.random()*3.14; u=(xx*np.cos(an)+yy*np.sin(an))/w; v=(yy*np.cos(an)-xx*np.sin(an))/(w*r.uniform(.55,.95)); f=np.clip(1.25-(u*u+v*v),0,1); s_=(slice(cy-k,cy+k+1),slice(cx-k,cx+k+1))
        if bc[s_].shape[:2]!=f.shape: continue
        cc=RGB(.74,.69,.59)*r.uniform(.66,1.08)*RGB(1,r.uniform(.95,1.),r.uniform(.86,1.)); bc[s_]=mix(bc[s_],np.broadcast_to(cc.astype(np.float32),bc[s_].shape),(f*.85).astype(np.float32)); h[s_]+=.0035*f*min(w,3)/2
    for P in HERBS: q=dpoly(X,Y,P); bc=mix(bc,RGB(.42,.33,.22)*(1+.10*b)[...,None],(.85*ss(.10,-.0,q+.05*b)).astype(np.float32))
    bed=drect(X,Y,GARDEN); bc=mix(bc,RGB(.55,.45,.30)*(1+.05*b)[...,None],.85*ss(.05,-.05,bed-.02+.03*a)*(1-m))
    wet=np.exp(-(drect(X,Y,(8.4,7.6,12.0,9.2))/.55)**2)*ss(-1.2,1.2,a+.5); wet=np.maximum(wet,.9*np.exp(-(dline(X,Y,[(10.6,8.1),(10.5,6.4)])/.22)**2)); wet=np.maximum(wet,.55*np.exp(-(ddrain(X,Y)/.20)**2)); sh=np.exp(-(np.hypot(X-SHADE[0],Y-SHADE[1])/SHADE[2])**4); wet=np.maximum(wet,.42*sh*ss(-.3,1.2,a+.6*R)); wet=np.maximum(wet,.30*R*ss(.2,1.4,c))
    bc=bc*mix(RGB(*TONE_TURF)*np.ones(3,np.float32),RGB(*TONE_EARTH)*np.ones(3,np.float32),m)
    bc=bc*(1-.36*wet)[...,None]; rgh=.95-.33*wet
    lit=np.exp(-(np.hypot(X-9.7,Y-15.)/4.6)**2)*.8+.10; k_=ss(1.55,2.1,noise(n,1.0,205,60,260)); bc=mix(bc,RGB(.60,.44,.23)*(1+.12*b)[...,None],(.75*k_*ss(.15,.9,lit+.15*c)).astype(np.float32))
    def stamp(x,y,ang,kind):
        H=int(.13*px); cx=int((x-ox)*px); cy=int((S-(y-oy))*px)
        if not(H<cx<n-H and H<cy<n-H): return
        yy,xx=np.mgrid[-H:H,-H:H]/px; u=xx*np.cos(ang)-yy*np.sin(ang); v=xx*np.sin(ang)-yy*np.cos(ang); q=np.hypot(u/.062,v/.070)
        if kind: f=np.exp(-((q-.86)/.26)**2)*(v>-.045)*.8+.45*np.exp(-(q/.75)**4)
        else: f=np.exp(-((u/.042)**4+(v/.115)**4))*.6
        f=f*r.uniform(.2,.85)*(.75+.35*r.random(f.shape)); s_=(slice(cy-H,cy+H),slice(cx-H,cx+H)); mm=m[s_]; h[s_]-=.008*f*mm; bc[s_]*=(1-.20*f*mm)[...,None]
    def walk(P,kind,step,off,rep_):
        P=np.array(P,float)
        for _ in range(rep_):
            o=r.normal(0,off); side=1
            for p,q in zip(P,P[1:]):
                L=np.linalg.norm(q-p); d=(q-p)/L; s=r.random()*step
                while s<L:
                    side=-side; w=p+d*s+np.array([-d[1],d[0]])*(o+side*(.13 if kind else .1)+r.normal(0,.03)); s+=step*r.uniform(.8,1.2)
                    if r.random()<.72: stamp(*w,np.arctan2(d[0],d[1])+r.normal(0,.15),kind)
    walk(LANE_EXT,1,.62,.55,8); walk(BRANCH+LEAD[1:],1,.62,.4,4); walk(STOP,1,.6,.12,3); walk(FOOT+[(10.5,36)],0,.62,.2,6); walk(SPUR,0,.5,.1,5)
    for k,P in CLINK: walk(P[:,:2],0,.55,.14,5)
    for _ in range(9): a0=r.random()*6.3; q0=r.uniform(.45,.85); walk([(12.55+q0*np.cos(a0+q),8.5+1.5*q0*np.sin(a0+q)) for q in (0,.5,1.,1.5)],1,.45,.06,1)   # horses turning at the basin
    walk([(18.6,9),(19,12.2),(19,15.2)],0,.62,.2,4)
    for _ in range(26): a0=r.random()*6.3; walk([(TURN[0]+3.1*np.cos(a0+q),TURN[1]+3.1*np.sin(a0+q)) for q in (0,.3,.6)],1,.62,.3,1)
    det=np.ones(X.shape,np.float32)
    if name=='Ground':
        bc,det=meet_woods(bc,X,Y,sd,np.clip(b,-1.2,1.2)); seam={}
        for nm,own,T in (('south',bc[(n-1)-np.arange(int(.12*px))],strip('South_Y-1_to_0')[-15:]),('north',bc[int((S-29)*px)+1+np.arange(int(.12*px))],strip('North_Y29_to_30')[:15]),('west',bc[int((S-29)*px)+1:,:int(.12*px)].swapaxes(0,1)[:,::-1],strip('West_X-1_to_0')[:,-15:].swapaxes(0,1)),('east',bc[int((S-29)*px)+1:,n-int(.12*px):].swapaxes(0,1)[:,::-1],strip('East_X32_to_33')[:,:15].swapaxes(0,1))):
            f=lambda a:np.stack([q.mean(0) for q in np.array_split(lin(a).mean(0),58)]); e=np.abs(f(own)-f(T)); seam[nm]=dict(max_linear_difference=round(float(e.max()),4),mean=round(float(e.mean()),4))
        json.dump(dict(note='Unlit linear base colour each side of the join, 0.12 m deep, averaged in about 0.5 m steps',edges=seam),open(os.path.join(os.path.dirname(HERE),'Logs','SeamColour.json'),'w'),indent=1); print('SEAM',seam,flush=True)
    if name=='PreviewSouth':     # stand-in outside the plot, painted with the wood's own strips so the join can be judged
        a10=strip('South_Y-10_to_0'); a1=strip('South_Y-1_to_0'); w=ss(9.8,7.5,-Y+.8*b)[...,None]; dark=np.array((.23,.14,.066)); L=lin(bc)*np.where(-Y>4,np.clip(1-.05*(-Y-4),.5,1),1)[...,None]; L=L*(1-w)+pick(lin(a10),X/32,1+Y/10)*w; w=ss(1.,.7,-Y)[...,None]; bc=enc(L*(1-w)+pick(lin(a1),X/32,1+Y)*w); det=ss(0,.4,-Y)
    if name=='PreviewNorth': w=ss(1.,.5,Y-29+.15*b)[...,None]; bc=enc(lin(bc)*(1-w)+pick(lin(strip('North_Y29_to_30')),X/32,Y-29)*w); det=ss(0,.4,Y-29)
    png(f'{out}/T_{name}_BC.png',u8(bc)); png(f'{out}/T_{name}_N.png',u8(normal(h,S)*.5+.5)); png(f'{out}/T_{name}_R.png',u8(rgh[::4,::4])); png(f'{out}/T_{name}_Mask.png',u8(np.stack([m,det,wet],-1)[::2,::2])); print('ground composite',name,n,flush=True)
if __name__=='__main__':
    import sys; sys.path.insert(0,HERE); T=os.path.join(os.path.dirname(HERE),'Textures'); composite(T); composite(T,'PreviewSouth',4096,0,-32); composite(T,'PreviewNorth',2048,0,29)
    for q,z in (((16,0),-.2955),((15,9),-.031),((12.26,8.6),.06),((28.9,6.9),-.2),((28.9,15.5),-.04),((28.9,18.5),.26),((19,12.2),-.09),((19,15.2),.26),((13.5,24),-.0029),((6.42,9.44),.20),((6.55,14.86),.0877),((8.84,26.48),-.0493)): print(q,'want',z,'got',round(float(grade(*q)),3),'raw',round(float(raw(*q)),3))
