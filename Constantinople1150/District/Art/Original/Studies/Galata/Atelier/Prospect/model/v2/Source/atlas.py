"""Original 1024 px multiplier atlas, painted in numpy. Near-white cells modulate the per-corner Tint. No photographs, no lighting bake."""
from common import *
N=1024
CELL={'curtain':(0,0,1024,128),'tower':(0,128,256,384),'brick':(256,128,512,384),'roof0':(512,128,768,384),'roof1':(768,128,1024,384),'ground':(0,384,256,640),'leaf':(256,384,512,640),
 'tall0':(512,384,768,640),'tall1':(768,384,1024,640),'tall2':(0,640,256,896),'tall3':(256,640,512,896),'tall4':(512,640,768,896),'tall5':(768,640,1024,896),'white':(0,896,256,1024),'low0':(256,896,512,1024),'low1':(512,896,768,1024),'low2':(768,896,1024,1024)}
def uv(cell,u,v):
    x0,y0,x1,y1=CELL[cell]; p=3; return ((x0+p+min(1,max(0,u))*(x1-x0-2*p))/N,(y0+p+min(1,max(0,v))*(y1-y0-2*p))/N)
def paint():
    R=np.random.default_rng(1150); A=np.ones((N,N,3),np.float32)
    def soft(h,w,cy,cx):       # smooth value noise with about cy by cx patches
        g=R.random((cy+2,cx+2)); y=np.linspace(0,cy,h); x=np.linspace(0,cx,w); i=y.astype(int); j=x.astype(int); a=(y-i)[:,None]; b=(x-j)[None]; a=a*a*(3-2*a); b=b*b*(3-2*b)
        return (g[i][:,j]*(1-a)*(1-b)+g[i+1][:,j]*a*(1-b)+g[i][:,j+1]*(1-a)*b+g[i+1][:,j+1]*a*b)*2-1
    def put(n,c): x0,y0,x1,y1=CELL[n]; A[y0:y1,x0:x1]=np.clip(c,0,1)
    def blank(n,k=.05): x0,y0,x1,y1=CELL[n]; h,w=y1-y0,x1-x0; return np.repeat((.95+k*soft(h,w,5,7)+k*.6*soft(h,w,23,29))[:,:,None],3,2),h,w
    def streaks(c,h,w,k): s=np.clip(soft(4,w,2,w//9)[1],0,1); f=np.linspace(0,1,h)[:,None]**.7; c*=1-(k*s[None]*f)[:,:,None]*[.9,1,1.05]
    for n,cols,low in (('tall0',3,2),('tall1',4,3),('tall2',2,1),('tall3',3,1),('tall4',5,2),('tall5',3,3),('low0',2,0),('low1',3,0),('low2',4,0)):
        c,h,w=blank(n); y=np.linspace(0,1,h); streaks(c,h,w,.16); c*=(.74+.26*np.clip(y/.2,0,1))[:,None,None]
        if n in('tall1','tall3'): c[:int(h*.42)]*=[1,.80,.70]; c[int(h*.42):int(h*.45)]*=.6       # brick ground floor
        if n=='tall4': c[int(h*.40):int(h*.46)]*=[.62,.5,.42]                                     # timber jetty line
        def hole(u,v,ww,hh): X0,X1=int((u-ww/2)*w),int((u+ww/2)*w); Y0,Y1=int((v-hh/2)*h),int((v+hh/2)*h); c[Y0:Y1,X0:X1]=[.27,.22,.19]; c[max(0,Y0-3):Y0,X0-2:X1+2]*=1.08
        up=(.66,.19) if n[0]=='t' else (.55,.34)
        for k in range(cols): hole((k+.5)/cols+R.uniform(-.03,.03),up[0],.36/cols if cols>2 else .16,up[1])
        for k in range(low): hole((k+.5)/low+R.uniform(-.08,.08),.21,.13,.32 if k==0 else .17)
        c*=(1-.68*np.clip((y-.875)/.05,0,1))[:,None,None]      # painted recess under the tiles
        put(n,c)
    for n in ('roof0','roof1'):
        c,h,w=blank(n,.09); X=np.arange(w); c*=(.93+.07*np.sin(X*2*np.pi/8))[None,:,None]; c*=(1+.12*np.round(1.4*soft(h,w,4,11)))[:,:,None]; y=np.linspace(0,1,h); c*=(1-.45*np.clip((.09-y)/.05,0,1))[:,None,None]; c[int(h*.95):]*=1.1; put(n,c*.93)
    for n in ('curtain','tower','brick'):
        c,h,w=blank(n,.07); q=.6 if n=='brick' else 1; r=6 if n=='curtain' else 9
        for i in range(0,h,r):
            c[i:i+1]*=1-.10*q; b=R.random(w//14+2); c[i:i+r]*=(1+q*.10*(np.repeat(b,14)[:w]-.5))[None,:,None]
        H=lambda z:int((z+1.2)/(11.8 if n=='curtain' else 15.7)*h)
        if n!='brick':
            for z in ((3.0,5.6,8.1) if n=='curtain' else (3.0,5.8,8.6,11.4)): c[H(z):H(z)+max(3,h//46)]*=[.86,.60,.49]      # brick levelling bands
            y=np.arange(h); c*=(1-.48*np.clip((H(1.0)-y)/max(1,H(1.0)-H(.3)),0,1))[:,None,None]*np.array([.98,1,.97]); streaks(c,h,w,.34)
            p=soft(h,w,4,17 if n=='curtain' else 5)>.52; c[p]*=[.90,.88,.84]
        else: streaks(c,h,w,.16)
        put(n,c)
    c,h,w=blank('ground',.10); t=soft(h,w,15,15)+.7*soft(h,w,37,37); c[t>.62]=c[t>.62]*[.42,.50,.40]; f=soft(h,w,6,6)>.30; c[f&(np.arange(h)[:,None]//6%2==0)]*=[.91,.95,.87]; put('ground',c)
    c,h,w=blank('leaf',.12); t=soft(h,w,11,13)+.6*soft(h,w,27,31); c*=(.80+.26*np.clip(t,-1,1))[:,:,None]; put('leaf',c)
    return A
def image():
    import bpy
    p=os.path.join(ROOT,'Textures'); os.makedirs(p,exist_ok=True); a=np.ones((N,N,4),np.float32); a[:,:,:3]=paint(); im=bpy.data.images.new('GH_Atlas',N,N,alpha=False); im.colorspace_settings.name='sRGB'; im.pixels.foreach_set(a.ravel()); im.filepath_raw=os.path.join(p,'GH_Atlas.png'); im.file_format='PNG'; im.save(); return im.filepath_raw
