"""Check the two proposed tracks against the *existing* north shore scenery.

Use the District Python environment with District/Tools on PYTHONPATH.
The proposed routes are planning inputs. No gameplay or terrain is changed.
"""
import json
from pathlib import Path
import numpy as np
from math import cos, sin, radians, hypot
from galata_site import bank, BANK, FORT, SEA, rot
from galata_ground import terrain
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon,LineString,Point
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from campaign_mesh import load
from collections import defaultdict
import cv2
import stonework

work=Path(__file__).resolve().parent
rd=stonework.ROOT
def get(path):return json.loads(path.read_text(encoding='utf-8-sig'))

t=terrain()
def hgt(u,v):return t(*bank(u,v,0)[:2])-SEA

def mesh(k):
 v,f=load(rd/'Art'/'Scene'/(k+'.regia'))
 p=v['pos'].astype(float)
 x,y,z=p.T
 c,s=cos(radians(BANK)),sin(radians(BANK))
 a=np.column_stack(((x-FORT[0])*c+(y-FORT[1])*s,(y-FORT[1])*c-(x-FORT[0])*s,z-SEA))
 return a,f[:,:3]
def hulls(k):
 a,f=mesh(k)
 uq,inv=np.unique(np.round(a,4),axis=0,return_inverse=True)
 b=inv.ravel()[f]
 rows=b.ravel()
 cols=b[:,[1,2,0]].ravel()
 n,lbl=connected_components(csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(uq),len(uq))),directed=False)
 order=np.argsort(lbl)
 groups=np.split(order,np.cumsum(np.bincount(lbl))[:-1])
 h=[]
 for i,ix in enumerate(groups):
  p=uq[ix]
  if len(ix)<3: continue
  points=cv2.convexHull(p[:,:2].astype('f')).reshape((-1,2))
  if len(points)<3 or cv2.contourArea(points)<.01:continue
  h.append(dict(id=k+'_'+str(i),z=[round(float(p[:,2].min()),3),round(float(p[:,2].max()),3)],uv=np.round(points.astype(float),3).tolist()))
 return h
def save_hulls():
 for k in ('SykaiGardens','SykaiStones','SykaiPlots','SykaiStages'):
  a=hulls(k)
  (work/(k+'.json')).write_text(json.dumps(a,separators=(',',':')),encoding='utf8')
def report():
 p,f=mesh('Sykai')
 tri=p[f]
 tri=tri[((tri[:,:,0].max(axis=1)>-300)&(tri[:,:,0].min(axis=1)<430)&(tri[:,:,1].max(axis=1)>-1120)&(tri[:,:,1].min(axis=1)<70))]
 choose=cKDTree(tri[:,:,:2].mean(axis=1))
 def baked(q):
  samples=[]
  for a in np.array_split(q,max(1,len(q)//420)):
   _,ii=choose.query(a,k=44)
   q0=tri[ii]
   p0,p1,p2=q0[:,:,0,:],q0[:,:,1,:],q0[:,:,2,:]
   def cross(u,v):return u[:,:,0]*v[:,:,1]-u[:,:,1]*v[:,:,0]
   v1=p1-p0;v2=p2-p0;v=a[:,None,:]-p0[:,:,:2]
   k=cross(v1,v2)
   c1=cross(v,v2)/k;c2=cross(v1,v)/k
   mask=(c1>=-1.e-7)&(c2>=-1.e-7)&(c1+c2<=1.0000001)
   if not np.all(mask.any(axis=1)): raise ValueError('No terrain triangle at '+str(a[~mask.any(axis=1)][0]))
   h=(p0[:,:,2]+c1*v1[:,:,2]+c2*v2[:,:,2])
   samples.append(h[np.arange(len(h)),np.argmax(mask,axis=1)])
  return np.concatenate(samples)
 field=np.loadtxt(work/'Ground.csv',delimiter=',',skiprows=1)
 villa=baked(np.c_[201+field[:,0],-688.5-field[:,1]])
 d={}
 d['SpringLane']=dict(modelHeight=57.47,groundRange_m=[float(villa.min()), float(villa.max())],maxHeightDiff_m=abs(villa-field[:,2]-57.47).max())
 print('villa',d['SpringLane'])
 obst={k:[Polygon(x['uv']) for x in json.loads((work/(k+'.json')).read_text())] for k in ['SykaiGardens','SykaiStages','SykaiStones','SykaiPlots']}
 actors=get(rd/'Art/Scene/world.json')['actors']
 features=defaultdict(list)
 for a in actors:
  if a[0].startswith(('Prospect','DistantTree','SykaiBush')) and hypot(a[1]-FORT[0],a[2]-FORT[1])<1400:
   uv=rot(a[1]-FORT[0],a[2]-FORT[1],-BANK)
   if not(-405<uv[0]<490 and -1160<uv[1]<110):continue
   cat='tree' if a[0].startswith('DistantTree') else 'shrub' if a[0].startswith('SykaiBush') else 'home'
   features[cat].append((*uv,a[5],a[4]-BANK))
 for name in ['Coppice','RidgeRoad']:
  controls=np.array(get(work/(name+'.json'))['control']);ch=np.r_[0,np.cumsum(np.linalg.norm(np.diff(controls,axis=0),axis=1))]
  C=CubicSpline(ch,controls,bc_type='natural');knots=np.linspace(0,ch[-1],int(ch[-1]*4)+1)
  q=C(knots);src=hgt(*q.T);cover=baked(q)
  l=LineString(q);diff=cover-src
  lens=np.linalg.norm(np.diff(q,axis=0),axis=1)
  g=np.diff(cover)/lens
  with np.errstate(invalid='ignore'):
   margins={kk:min(float(a.distance(l)) for a in polys) for kk,polys in obst.items()}
  props={k:min(l.distance(Point(u,v)) for u,v,w,y in values) for k,values in features.items()}
  d[name]=dict(plan_m=l.length,ground_m=np.hypot(lens,np.diff(cover)).sum(),gradeBaked_pct=100*abs(g).max(),gradeModel_pct=100*abs(np.diff(src)/lens).max(),datum_m=cover[[0,-1]].tolist(),maxDelta_m=abs(diff).max(),minCentreToHull_m=margins,minCentreToAnchor_m=props)
  print(name,[round(float(q),3) for q in [l.length,d[name]['ground_m'],abs(g).max()*100,abs(diff).max(),min(margins.values()),props['home'],props['tree'],props['shrub']]])
 (work/'SiteAudit.json').write_text(json.dumps(d,indent=2))
 (work/'SurveyAnchors.json').write_text(json.dumps({k:np.round(v,2).tolist() for k,v in features.items()},separators=(',',':')))

if __name__=='__main__':
 save_hulls()
 report()
