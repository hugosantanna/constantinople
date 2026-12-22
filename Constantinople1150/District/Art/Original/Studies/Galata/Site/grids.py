"""Regenerate the drawing artists' metre grids in the north-shore bank frame.

No terrain is authored here. The same existing world supplies the camera checks.
"""
from survey import work,rd,hgt,get,rot,FORT,bank,BANK,terrain
from galata_ground import roads
from galata_barrier import START,WALL
from galata_site import station,angle
import numpy as np
from math import radians
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
import csv,json

w=get(rd/'Art/Scene/world.json')
def uv(row):return rot(row[1]-FORT[0],row[2]-FORT[1],-BANK)
def curve(points):
 p=np.asarray(points,dtype=float);r=np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum();k=np.r_[0.,r];s=CubicSpline(k,p,bc_type='natural')
 j=np.linspace(0,k[-1],int(k[-1])*2+1)
 q=s(j);z=hgt(*q.T);d=np.r_[0.,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
 vel=s(j,1);acc=s(j,2);radius=np.linalg.norm(vel,axis=1)**3/(abs(vel[:,0]*acc[:,1]-vel[:,1]*acc[:,0])+1.e-8)
 grade=np.gradient(z,d)
 return q,z,d,grade,radius

def sample(file):
 pts=get(work/(file+'.json'))['control']
 q,z,d,g,r=curve(pts)
 idx=np.unique(np.r_[np.searchsorted(d,np.arange(0.,d[-1],2.)),len(q)-1])
 np.savetxt(work/(file+'.csv'),np.c_[d,q,z,g*100.,r][idx],delimiter=',',header='station_m,bank_u_m,bank_v_m,elevation_above_game_sea_m,grade_percent,radius_m',fmt='%.4f',comments='')
sample('Coppice')
sample('RidgeRoad')
a=work
u,v=np.meshgrid(np.arange(-62,366,2),np.arange(-1070,-500,2))
z=hgt(u,v);road=roads(u,v)
np.savetxt(a/'WoodsGround.csv',np.c_[u.ravel(),v.ravel(),z.ravel(),road.ravel()],fmt=['%d','%d','%.3f','%.2f'],delimiter=',',header='bank_u,bank_v,elevation_above_game_sea_m,existing_path_proximity_m',comments='')
with (a/'WoodsPreserve.csv').open('w',newline='') as f:
 cw=csv.writer(f);cw.writerow(['key','u','v','yaw_relative_to_bank','scale','z_m'])
 for s in w['actors']:
  if not s[0].startswith(('DistantTree','SykaiBush','Prospect')):continue
  u,v=uv(s)
  if -72<u<376 and -1090<v<-490:cw.writerow([s[0],round(u,4),round(v,4),round(s[4]-BANK,4),s[5],round(hgt(u,v),3)])

u,v=np.meshgrid(np.arange(-300,81,2),np.arange(-280,51,2))
z=hgt(u,v)
np.savetxt(a/'PortGround.csv',np.c_[u.ravel(),v.ravel(),z.ravel()],fmt=['%d','%d','%.3f'],delimiter=',',header='bank_u_right,bank_v_seaward,Z_above_model_sea_m',comments='')
import csv
with (a/'PortPreserve.csv').open('w',newline='') as f:
 out=csv.writer(f)
 out.writerow(['key','u','v','yaw_deg_relative_to_bank','scale'])
 for k,p in [('chainStart',START),('chainEnd',WALL)]+[('fortCorner',station(u,v,0)) for u,v in [(-20,-25),(20,-25),(20,25),(-20,25)]]:out.writerow([k,*np.round(uv([k,*p]),3),0,1])
 for q in w['actors']:
  if not q[0].startswith(('DistantTree','SykaiBush','Prospect')):continue
  u,v=uv(q)
  if -295<u<65 and -270<v<45:out.writerow([q[0],round(u,4),round(v,4),round(q[4]-BANK,3),q[5]])

def zloc(x,y):return hgt(201+np.asarray(x),-688.5-np.asarray(y))-57.47
xx,yy=np.meshgrid(np.arange(0,32.01,.5),np.arange(0,29.01,.5))
np.savetxt(work/'Ground.csv',np.c_[xx.ravel(),yy.ravel(),zloc(xx,yy).ravel()],delimiter=',',fmt=['%.1f','%.1f','%.4f'],header='local_right_x_m,local_uphill_y_m,z_relative_to_model_57.47_m',comments='')
root=work
p=get(root/'Coppice.json')['control']
q,z,d,g,r=curve(p)
ix=np.unique(np.r_[np.searchsorted(d,np.arange(0.,d[-1],2.)),len(q)-1])
dirs=np.gradient(q,axis=0);dirs/=np.linalg.norm(dirs,axis=-1)[:,None]
right=np.stack((-dirs[:,1],dirs[:,0]),axis=1)
with (root/'CrossSlopes.csv').open('w') as f:
 f.write('station_m,right_offset_m,u,v,z_m\n')
 for b in [-22,-18,-15,-12,-10,-8,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6,8,10,12,15,18,22]:
  uv1=q[ix]+right[ix]*b
  np.savetxt(f,np.c_[d[ix],np.full(len(ix),b),uv1,hgt(*uv1.T)],fmt='%.4f',delimiter=',')
import csv
kt=cKDTree(q)
with (root/'GroveTrees.csv').open('w',newline='') as f:
 cw=csv.writer(f);cw.writerow(['type','u','v','scale','station_m','signed_offset_m','ground_z_m'])
 for a in w['actors']:
  if not a[0].startswith(('SykaiBush','DistantTree')):continue
  u,v=uv(a);delta,i=kt.query([u,v])
  if delta>50.:continue
  cw.writerow([a[0]]+[round(l,4) for l in (u,v,a[5],d[i],np.sign(np.dot([u,v]-q[i],right[i]))*delta,hgt(u,v))])

f=work
def eye(u,v,h):return bank(u,v,float(hgt(u,v))+h)
def look(name,cam,at,fov=67.):
 p,yaw=angle(cam,at)
 return [name,*[round(a,5) for a in (cam[0],cam[1],cam[2]-1.699,p,yaw)],2.30,True,False,float(fov)]
stops=[
 look('Inland',eye(44,-1011,2.34),eye(40,-954,1.59),78.),
 look('Grove',eye(82,-737,2.34),eye(123,-694,1.60),77.),
 look('Glimpse',eye(163,-660,2.34),eye(217,-704,3.30),69.),
 look('RideIn',eye(213,-642,2.34),eye(217,-704,2.95),67.),
 look('Gate',eye(217,-676,2.34),eye(217,-709,3.07),76.),
 look('Yard',eye(207,-696,1.70),eye(223,-706,1.93),72.),
 look('Slope',eye(237,-702,1.70),eye(196,-702,1.70),76.),
 look('Fields',eye(194,-728,23.7),eye(218,-690,2.10),78.),
 look('Village',eye(140,-583,67.),eye(216,-688,1.),73.),
 look('Reveal',eye(168,-559,2.34),(0,0,27.),54.),
 look('Ridge',eye(120,-398,2.34),(0,0,30.),63.),
 look('Climb',eye(72,-263,28.),bank(6,-96,5.41),74.),
 look('Jetty',bank(-158,48,6.),bank(-41,-88,10.),70.),
 look('Town',bank(155,225,94.),bank(-54,-116,10.),63.),
 look('Fort',bank(-61,108,13.),bank(-15,-13,8.1),61.)]
(f/'QuarterArt.json').write_text(json.dumps(dict(stops=stops),indent=1),encoding='utf8')
