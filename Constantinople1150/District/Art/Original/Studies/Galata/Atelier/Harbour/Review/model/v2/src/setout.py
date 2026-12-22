"""Set-out read from the approved drawing schedules. Drawing Y (seaward) becomes N = -Y inland, once, here."""
import json,csv,math,os,numpy as np
IN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','inputs')
J=lambda n:json.load(open(os.path.join(IN,n),encoding='utf8'));T_=lambda n:list(csv.DictReader(open(os.path.join(IN,n),encoding='utf8')))
S=J('HarbourSetout.json')          # issue 2, already placed
BAS=J('ModuleBasis.json')          # the unturned kit. Houses and their contents are built here, then moved once by D[id]
rows=T_('PackSetout.csv')
LANE=np.array([[float(r['x_m']),-float(r['y_m']),float(r['design_z_m'])]for r in rows]) # ridge -> court
B={}
for b in BAS['buildings']:
    B[b['id']]=dict(b,x0=b['left'],x1=b['right'],n0=-b['front'],n1=-b['rear'],cx=b['centre_xy'][0],cn=-b['centre_xy'][1])
OPEN=BAS['openings'];EX={k:dict(v,x0=v['bounds'][0],x1=v['bounds'][2],n0=-v['bounds'][3],n1=-v['bounds'][1])for k,v in BAS['projecting_elements'].items()}
EXPOSTS={k:[(x,-y)for x,y in v.get('posts',[])]for k,v in EX.items()}
# old_world -> new_world, Blender axes: translate(new) rotZ(Rz) translate(-old)
D={};RZ={}
for r in T_('Transforms.csv'):
    q=math.radians(float(r['Rz_Blender_deg']));c,s=math.cos(q),math.sin(q);a=np.array([float(r['X1']),-float(r['Y1']),float(r['Z1'])]);e=np.array([float(r['X2']),-float(r['Y2']),float(r['Z2'])])
    M=np.eye(4);M[:2,:2]=[[c,-s],[s,c]];M[:3,3]=e-M[:3,:3]@a;D[r['id']]=M;RZ[r['id']]=float(r['Rz_Blender_deg'])
def turn(k,x,n):M=D[k];return M[0,0]*x+M[0,1]*n+M[0,3],M[1,0]*x+M[1,1]*n+M[1,3]
def turned(k,poly):return [tuple(float(v)for v in turn(k,*p))for p in poly]
WALL={k:turned(k,[(b['x0'],b['n0']),(b['x1'],b['n0']),(b['x1'],b['n1']),(b['x0'],b['n1'])])for k,b in B.items()}
_w=np.array(S['western_foot_lane_xyz']);westz=lambda n:np.interp(n,-_w[:,1],_w[:,2])
_l=LANE[LANE[:,1]<=67.0001][::-1];lanez=lambda n:np.interp(n,_l[:,1],_l[:,2])
_t=[(-50,1.84)]
for f in S['market_stair']:_t+=[(-f['first_y'],f['lower']),(-f['top_y'],f['upper'])]
_t=np.array(_t);stairz=lambda n:np.interp(n,_t[:,0],_t[:,1])
flat=lambda z:(lambda x,n:np.zeros(np.shape(np.asarray(x,float)+np.asarray(n,float)))+z)
R=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
FRONT=[(x,-y)for x,y in S['quay']['front_xy']]
def _ccw(p):
    p=[tuple(q)for q in p]
    if p[0]==p[-1]:p=p[:-1]
    return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1]for i in range(len(p)))>0 else p[::-1]
def _edge(z0,sg):
    def f(x,n):
        x=np.asarray(x,float);d=-(x+47.6)if sg>0 else x+43.6;t=np.clip(1-d/1.4,0,1);return z0*(1-t)+lanez(n)*t
    return f
def _q(x,n):x=np.asarray(x,float);n=np.asarray(n,float);return np.where((x<=-47.6)&(n>16),_edge(1.84,1)(x,n),1.84)
_h=np.array([(x,-y)for x,y in J('SurfaceLoops.json')['hide_path_xy']])
def _hide(x,n):
    x,n=np.broadcast_arrays(np.asarray(x,float),np.asarray(n,float));best=np.full(x.shape,1e9);D0=np.zeros(x.shape);L=0
    for a,b in zip(_h,_h[1:]):
        e=b-a;l=np.hypot(*e);t=np.clip(((x-a[0])*e[0]+(n-a[1])*e[1])/l**2,0,1);d=np.hypot(x-a[0]-e[0]*t,n-a[1]-e[1]*t);m=d<best;best=np.where(m,d,best);D0=np.where(m,L+l*t,D0);L+=l
    return 2.15+1.37*np.clip((D0-2.28)/(L-4.14),0,1)
HF={'Q':_q,'D':lambda x,n:westz(n)+0*np.asarray(x,float),'Hide path':_hide,'Hitch strip':lambda x,n:lanez(n)+0*np.asarray(x,float),'Silk':_edge(4.36,-1)}
for k,z in {'M2 yard':2.68,'M3 yard':3.52,'M4 yard':4.36,'M back':5.20}.items():HF[k]=_edge(z,1)
for k,z in {'B1 apron':1.84,'B1 floor':1.84,'S2 floor':4.36,'D0':1.84,'W2 yard':2.68,'W3 yard':3.52,'W4 yard':4.36,'W back':5.20,'B2 yard':3.52,'B3 yard':4.36,'T1 yard':2.15}.items():HF[k]=flat(z)
LOOP={k:[_ccw([(x,-y)for x,y in c['outline_xy']])for c in v['components']]for k,v in J('SurfaceLoops.json')['loops'].items()}
QUAY=LOOP['Q'][0]
LAND=[R(-64,16,-59,18.8)]+[R(-64,20.7+10*i,-59,(28.8+10*i)if i<3 else 57.5)for i in range(4)]
CHEEKS=[(r['row'],-float(r['toe_Y']),-float(r['end_Y']))for r in T_('Cheeks.csv')]
SLIPZ=lambda x,n:np.asarray(1.84-(11.6-np.asarray(n,float))*3.44/19.4)+0*np.asarray(x,float)
SLIP=R(-83.3,-7.8,-78.1,11.6)
def strip(line,w):
    P=np.array(line,float);t=np.gradient(P[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.stack([-t[:,1],t[:,0]],1)
    return P[:,:2]+nn*w/2,P[:,:2]-nn*w/2
def dens(P,d=.5):
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))];q=np.linspace(0,L[-1],int(L[-1]/d)+2)
    return np.stack([np.interp(q,L,P[:,i])for i in range(P.shape[1])],1)
TRAIL=np.array([[x,-y,z]for x,y,z in S['upper_foot_path_xyz']]);TRAIL=TRAIL[::4]
SPUR=dens([(x,-y,z)for x,y,z in S['foot_spur_xyz']],.5)
# Existing ground, bilinear, sampled through the same bank transform as the drawings.
a=np.loadtxt(os.path.join(IN,'PortGround.csv'),skiprows=1,delimiter=',')
U,V=np.unique(a[:,0]),np.unique(a[:,1]);Z=a[:,2].reshape(len(V),len(U));c28,s28=math.cos(math.radians(28)),math.sin(math.radians(28))
def bank(x,n):y=-np.asarray(n,float);x=np.asarray(x,float);return -72+c28*x-s28*y,-42+s28*x+c28*y
def unbank(u,v):
    u=np.asarray(u,float)+72;v=np.asarray(v,float)+42;return c28*u+s28*v,-(-s28*u+c28*v)
def ground(x,n):
    u,v=bank(x,n);u=np.clip(u,U[0],U[-1]-1e-6);v=np.clip(v,V[0],V[-1]-1e-6)
    i=np.clip(np.searchsorted(U,u,'right')-1,0,len(U)-2);j=np.clip(np.searchsorted(V,v,'right')-1,0,len(V)-2)
    p=(u-U[i])/(U[i+1]-U[i]);q=(v-V[j])/(V[j+1]-V[j])
    return Z[j,i]*(1-p)*(1-q)+Z[j,i+1]*p*(1-q)+Z[j+1,i]*(1-p)*q+Z[j+1,i+1]*p*q

# limit of disturbance, in quay axes: one outside contour and the holes that keep existing ground
LIM=[]
for m in J('WorkLimits.json')['mask']:
    for i,h in enumerate([m['outside']]+m['holes']):u=np.array(h);LIM.append((i==0,np.stack(unbank(u[:,0],u[:,1]),1)))
