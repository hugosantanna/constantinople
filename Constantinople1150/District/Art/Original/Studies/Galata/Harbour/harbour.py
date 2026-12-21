"""Galata's waterfront. Approved A, drawing issue 1. 2D coordinates in metres."""
from math import *
from pathlib import Path
import csv, numpy as np, shapely as shp
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from scipy.interpolate import RegularGridInterpolator
site=Path(__file__).parent / 'evidence'
a=np.loadtxt(site/'PortGround.csv',skiprows=1,delimiter=',')
U,V=np.unique(a[:,0]),np.unique(a[:,1]);Z=a[:,2].reshape(len(V),len(U))
G=RegularGridInterpolator((V,U),Z)
def z(u,v):
 return float(G([[v,u]])[0])
def rot(x,y,b):
 c,s=cos(radians(b)),sin(radians(b));return x*c-y*s,y*c+x*s
def bank(x,y):
 u,v=rot(x,y,28);return u-72,v-42
def loc(u,v):
 return rot(u+72,v+42,-28)
def L(x,y):return z(*bank(x,y))
siteobjs=[(i+2,k,float(u),float(v),float(yaw),float(sc)) for i,(k,u,v,yaw,sc) in enumerate(list(csv.reader((site/'PortPreserve.csv').open()))[1:])]

from shapely.geometry import mapping
from scipy.interpolate import CubicHermiteSpline
import hashlib,json
from itertools import combinations
from collections import Counter
root=site.parent
def datafile(s): return root/s
def pt(x,y): return [round(float(x),5),round(float(y),5)]
def coords(ps):return [pt(*t) for t in ps]
def outlines(g):return [coords(q.exterior.coords)for q in shp.get_parts(g)if isinstance(q,Polygon)]
def quad(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rotbox(x,y,w,d,yaw):return Polygon([(x+u,y+v)for u,v in [rot(a,b,yaw)for a,b in quad(-w*.5,-d*.5,w*.5,d*.5)]])
def loadmesh(n):return [(a['id'],Polygon([loc(*uv)for uv in a['uv']]).buffer(0),a['z'])for a in json.loads((site/(n+'.json')).read_text())]
mesh={k:loadmesh(k)for k in ('SykaiGardens','SykaiStones','SykaiStages','SykaiPlots')}
fort=Polygon([loc(u,v)for i,k,u,v,yaw,sc in siteobjs if k=='fortCorner'])
chain=LineString([loc(u,v)for i,k,u,v,yaw,sc in siteobjs if k.startswith('chain')])
def fortpt(x,y):return loc(*rot(x,y,-14))
fortstep=Polygon([fortpt(*a)for a in quad(-2.25,-33.1,2.25,-24.85)])
mooring=Polygon([fortpt(*a)for a in quad(-15.4,25,-3.7,34.25)])
gates=unary_union([fort,fortstep,mooring])
stages=[unary_union([p for i,p,z0 in mesh['SykaiStages']if (p.centroid.x<40)==western]).convex_hull for western in [True,False]]
trees=[];bushes=[];standins=[]
for i,k,u,v,yaw,sc in siteobjs:
 x,y=loc(u,v)
 if k.startswith(('DistantTree','SykaiBush')):
  j=int(k[-1]);tree=k.startswith('Distant')
  if tree:r=[1.17,1.26,2.74,2.31,2.24][j]*1.057 + (.275+.181+.113*1.37+.278 if j<2 else .275+.801+.411*1.37+.386)
  else:r=[1.778,1.128,1.34][j]*2.37
  (trees if tree else bushes).append((i,k,Point(x,y),sc*r))
 if k.startswith('Prospect'):
  j=int(k[8:]);w=9.611+sin(5*j)*2.;d=7.181+(j%4)*.627
  standins.append((i,k,rotbox(x,y,(w+1.2)*sc,(d+1.2)*sc,yaw-28)))
rows=[
('M1','Factor’s house',-57.8,-49,-17,7.2,1.84,6.30,'hip',.42,.45,'H'),
('M2','Carrier’s lodging',-57.15,-49.95,-28.60,5.40,2.68,6.10,'long gable',.44,.4,'R'),
('M3','Twine shop',-55.92,-49.20,-39.55,4.40,3.52,3.45,'gable',.43,.38,'W'),
('M4','Upper inn',-58.2,-49.45,-48.50,5.40,4.36,6.15,'hip',.42,.4,'R'),
('W1','Cooper’s shop',-73.2,-65.2,-17,6.6,1.84,3.55,'gable',.40,.42,'W'),
('W2','Chandler',-73.65,-66.85,-28.30,5.25,2.68,3.35,'hip',.40,.4,'W'),
('W3','Grain loft',-73.65,-65.30,-38.25,5.85,3.52,6.25,'hip',.42,.4,'R'),
('W4','Courtyard house',-72.60,-65.25,-50,4.25,4.36,5.95,'gable',.43,.4,'R'),
('B1','Hull shed',-84.5,-76.9,-11.60,14.4,1.84,3.55,'long gable',.42,.45,'B'),
('B2','Spar store',-87.8,-78.6,-32.6,7.4,3.52,3.80,'gable',.45,.42,'W'),
('B3','Shipwright’s loft',-86.65,-78.0,-44.8,6.65,4.36,6.10,'hip',.4,.42,'R'),
('S1','Silk workroom',-38.4,-26.8,-48,7.0,4.36,6.05,'hip',.4,.4,'R'),
('S2','Silk gallery',-23.40,-17,-39.5,10,4.36,3.25,'long gable',.41,.4,'S'),
('T1','Dry hide store',-106.4,-97.8,-20,5.8,2.15,3.05,'gable',.4,.35,'W')]
buildings=[]
for tag,use,a,b,f,d,z0,e,roof,pitch,t,kind in rows:
 w=round(b-a,3);h=round(e+((w if roof=='long gable' else d)/2+t)*pitch,5);x,y=(a+b)/2,f-d/2
 plan=box(a,f-d,b,f); over=plan.buffer(t,join_style=2)
 buildings.append(dict(id=tag,use=use,kit=kind,left=a,right=b,front=f,rear=round(f-d,4),width=w,depth=d,ffl=z0,wall=0 if kind in ['S','B']else .45,upper_wall=.28 if kind in ['R','H']else 0,storey=3.30 if kind=='H'else 3.0 if kind=='R'else None,eaves=e,form=roof,pitch=pitch,overhang=t,ridge=h,ridge_z=round(h+z0,5),centre_xy=pt(x,y),centre_bank=pt(*bank(x,y)),building_yaw_from_bank_deg=28,wall_xy=coords(list(plan.exterior.coords)[:-1]),corners_bank=[pt(*bank(*p))for p in list(plan.exterior.coords)[:-1]],wall_plan=plan,roof_plan=over))
by={b['id']:b for b in buildings}
# Opening centres in X for sea face and Y for returns. Offsets from building centre, heights from floor.
openings=[]
def op(kit,side,kind,centre,width,sill,spring,arch=0):
 openings.append(dict(kit=kit,face=side,kind=kind,offset=centre,clear_width=width,sill=sill,head_or_spring=spring,arch_radius=arch))
op('H','+Y','door',-2.28,1.44,0,2.30)
op('H','+Y','porters bay',1.60,3.68,0,2.68)
for c in [-2.76,-1.56]:op('H','+Y','paired brick arch',c,.80,4.20,5.12,.40)
op('H','+Y','shutter',2.13,1.10,4.20,5.57)
for c in [-1.70,1.30]:op('H','+X','shutter',c,1.02,4.20,5.57)
op('H','+X','barred vent',.30,.94,1.52,2.30)
op('H','-X','side entry',2.55,1.15,0,2.23)
op('H','-X','shutter',1.10,1.02,4.20,5.57)
op('H','-Y','stair light',-1.60,.77,4.45,5.50)
op('R','+Y','door',-1.72,1.25,0,2.23)
op('R','+Y','shutter',1.58,1.25,1.13,2.33)
for c in [-1.81,0,1.81]:op('R','+Y','shutter',c,1,3.91,5.15)
op('R','+X','shutter',.58,1.04,3.91,5.15)
op('R','-X','shutter',-.36,1.04,3.91,5.15)
op('R','-Y','stair light',-1.40,.72,4.18,5.21)
op('W','+Y','loading bay',.9,3.65,0,2.54)
op('W','+Y','door',-2.31,1.10,0,2.20)
op('W','+X','slat vent',-.48,1.02,1.38,2.27)
op('W','-X','slat vent',.48,1.02,1.38,2.27)
stairs=dict(H=dict(startX=2.4,endX=-2.445,axisY=-2.48,width=1.10,n=18,rise=3.30/18,going=.285,void=[-2.60,-3.14,1.91,-1.82]),R=dict(startX=2.10,endX=-2.06,axisY='-depth/2 + 1.05',width=1.04,n=17,rise=3.00/17,going=.26,void=[-2.2,'-depth/2 + .43',1.95,'-depth/2 + 1.69']))
shade=box(-57.70,-17,-52.10,-13)
porch=box(-51.94,-17,-48.67,-15.18)
shophood=box(-72.95,-17,-65.45,-15.35)
canopy=dict(edge=coords(shade.exterior.coords),high_z=4.79,low_z=4.34,sag=.16,post_diameter=.14,posts=[[-57.47,-13.22],[-52.33,-13.22]],wall_pins=[[-57.47,-17],[-52.33,-17]],rope=.024,edge_hem=.085,colour='patched warm ochre, linen',porch=dict(edge=coords(porch.exterior.coords),posts=[[-51.76,-15.36],[-48.85,-15.36]],post=.16,back_z=4.92,front_z=4.50,cover='clay pan tile'),cooper=dict(edge=coords(shophood.exterior.coords),posts=[[-72.75,-15.56],[-69.20,-15.56],[-65.65,-15.56]],post=.16,back_z=4.92,front_z=4.43))
street=[dict(id='F'+str(i+1),left=-64,right=-59,first_y=-18.8-10*i,top_y=-20.7-10*i,lower=round(1.84+i*.84,2),upper=round(2.68+i*.84,2),risers=6,rise=.14,goings=5,going=.38)for i in range(4)]
walk=box(-64,-57.5,-59,-16)
crosses=[dict(id='L'+str(i),y=-16-10*i,z=round(1.84+i*.84,2),width=3)for i in range(1,5)]
crossplan=[box(-74.5,c['y']-1.50,-47.6,c['y']+1.50)for c in crosses]
quayfront=[(-76.8,-1.5),(-74.2,1.80),(-67.8,2.10),(-64.5,4.0),(-58.50,4.0),(-55,3.2),(-47.5,4.90),(-38.5,4.90),(-34.6,3.15),(-25.4,2.65),(-21.5,1.15),(-18,-2)]
quay=Polygon(quayfront+[(-18,-7.4),(-35,-7.4),(-42.8,-10.8),(-43.6,-16.),(-47.6,-16),(-47.6,-17),(-74.0,-17),(-76.8,-13.5)])
jetty=box(-63.10,4,-59.90,15.20)
slip=box(-83.3,-11.6,-78.1,7.8)
turn=Point(-45.6,-5.7).buffer(5.50,quad_segs=96)
silk=Polygon([(-43.6,-47.5),(-38.4,-47.5),(-38.4,-48),(-23.4,-48),(-23.4,-40),(-39,-40),(-39,-44.5),(-43.6,-44.5)])
dry=box(-106.4,-20,-97.8,-12.3)
posts=dict(B1=[[x,y]for y in (-11.60,-15.20,-18.80,-22.4,-26)for x in(-84.38,-77.02)],S2=[[x,y]for y in (-39.62,-42.1,-44.5,-46.9,-49.38)for x in(-23.28,-17.12)])
pier=dict(bounds=coords(jetty.exterior.coords),z0=1.84,z1=1.32,ramp_end_y=9.2,posts=[[x,y]for y in (4.15,6.65,9.2,12.15,15)for x in (-62.88,-60.12)],diameter=.26,joist=[.18,.24],deck=.075,embed_below_bed=1.20)
slipway=dict(bounds=coords(slip.exterior.coords),front_z=1.84,end_z=-1.60,rail_centres_x=[-81.8,-79.6],rail=[.22,.14],use='hull skids only')
racks=dict(silk=[[[-36,-44],[-30.5,-44]],[[-35.2,-42.35],[-29.7,-42.35]]],hide=[[[-105,-16.1],[-99.1,-16.1]]],silk_height=2.48,hide_height=1.87)
def curve(p,t):
 q=np.array(p)
 return np.array([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]).T@q
def shoulder():
 a=np.array(loc(*ridge[-1,1:3])); b=np.array(loc(*ridge[-2,1:3]))
 t=np.linspace(0,1,501)
 h=a+14*(a-b)/np.linalg.norm(a-b)
 p=np.vstack((curve([a,h,[3.84,-117.4],[-14,-102.75]],t),curve([[-14,-102.75],[-28.272,-91.03],[-45.6,-87.8],[-45.6,-67]],t)[1:]))
 return p
ridge=np.loadtxt(site/'RidgeRoad.csv',delimiter=',',skiprows=1)
p=shoulder()
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]

L0=float(s[-1]); length=L0+61.3
sample=np.unique(np.round(np.r_[np.arange(0,length,.25),L0,L0+np.array([11,21,31,41,49,51,61.3])],6))
kn=np.array([0,11,27,44,67,76,86,L0,L0+41,L0+49,L0+51,length])
kz=np.array([ridge[-1,3],8.63,8.32,8.10,7.99,7.84,7.16,6.124,2.68,1.934,1.84,1.84])
ks=np.array([ridge[-1,4]/100,-.037,-.014,-.007,-.005,-.042,-.085,-.084,-.084,-.094,0,0])
profile=CubicHermiteSpline(kn,kz,ks)
def xy_at(t):
 t=np.asarray(t);x=np.interp(t,s,p[:,0]);y=np.interp(t,s,p[:,1])+np.maximum(0,t-L0)
 return np.column_stack([x,y])
rxy=xy_at(sample)
def roadz(y):return float(profile(L0+y+67))
xyfull=xy_at(np.r_[s,L0+np.arange(.1,61.31,.1)])
centre=LineString(xyfull)
road=centre.buffer(2,cap_style='flat')
access=unary_union([road,turn])
# Projecting upper rooms use the three R openings in their outer face.
extras={
'M2':dict(use='timber oriel',bounds=[-56.30,-28.60,-50.80,-27.30],soffit=2.72,high=5.84,low=5.48,sloping_axis='+Y',floor=3.00,wall=.18),
'W3':dict(use='plastered oriel',bounds=[-72.24,-38.25,-66.72,-37.08],soffit=2.72,high=5.94,low=5.56,sloping_axis='+Y',floor=3.00,wall=.18),
'M3':dict(use='rope bench lean-to',bounds=[-58.02,-43.67,-55.92,-39.90],soffit=2.75,high=3.27,low=2.95,sloping_axis='-X',posts=[[-57.84,-43.49],[-57.84,-40.08]]),
'W4':dict(use='recessed court porch',bounds=[-72.54,-50.0,-68.52,-48.15],soffit=2.60,high=3.23,low=2.81,sloping_axis='+Y',posts=[[-72.36,-48.33],[-68.70,-48.33]])}
for name,ex in extras.items():
 ex['xy']=coords(box(*ex['bounds']).exterior.coords)
 ex['post_or_joist']=.16
 ex['cover']='clay pantile'
 ex['low_clear_above_local_grade']=round(ex['soffit'],2)
# Follow the slope to the original ground colour track.
a0=np.array(loc(-128,-149));b0=np.array(loc(-4,-77))
y0=float(a0[1]+(-73-a0[0])*(b0[1]-a0[1])/(b0[0]-a0[0]))
trailxy=curve([[-61.5,-56.0],[-61.5,-62.9],[-69.50,-62.25],[-73,y0]],np.linspace(0,1,151))
trail_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(trailxy,axis=0),axis=1))]
trailz=5.20+(L(-73,y0)-5.20)*np.maximum(0,trail_s-1.60)/(trail_s[-1]-1.60)
trail=LineString(trailxy).buffer(1.50,cap_style='flat')
oldlane=LineString([loc(*a)for a in [(-239,-232),(-128,-149),(-4,-77),(63,-28),(157,-35)]])
# A cross-street gives 3 m of passage. A flat threshold transitions to the lane's exact level in the last 1 m.
# Narrow side joints are backed by a battered edge. Door entries are all level.
backyard=Polygon([(-87.8,-32.6),(-77.6,-32.6),(-77.6,-27),(-87.8,-27)])
westpath=box(-76.90,-57.5,-74.5,-9.8)
shorewalk=LineString([(-18,-5.7),(-13,-6.7),(-9.6,-8.3)]).buffer(1.25,cap_style='flat')
# This foot spur stops on existing ground before the retained jetty. No new walks in the grove.
walkmarks=[(-18,-5.7,1.84),(-13,-6.7,1.51),(-9.6,-8.3,L(-9.6,-8.3))]
# The west aisle meets the B2 and B3 courts via tapered sill strips.
westapron=box(-84.5,-11.6,-76.65,-9.8).difference(slip)
westcourts=[box(-87.8,-32.6,-76.9,-29),box(-86.65,-44.8,-76.9,-41.2)]
# A graded side lane, aligned by level with the four west joints. The path is for people.
westkn=[(-9.8,1.84),(-16,1.84),(-26,2.68),(-31.8,3.52),(-36,3.52),(-44.0,4.36),(-46,4.36),(-56,5.20),(-57.5,5.20)]
def westz(y):return float(np.interp(y,*np.array(westkn[::-1]).T))
# Short transition skirts tie the aprons to the graded west aisle.
# The dry store has a dedicated walk to the rear of the hull shed.
drywalk=LineString([(-98,-15.4),(-95,-19.8),(-92.5,-26.6),(-88,-28.8),(-86.5,-29.5)]).buffer(1,cap_style='flat')
workfaces={'upper path':trail,'quay':quay,'pier':jetty,'slip':slip,'stair':walk,'horse':access,'silk':silk,'dry':dry,'foot spur':shorewalk,'west aisle':westpath,'tannery path':drywalk}
for i,p0 in enumerate(crossplan+westcourts+[westapron]):workfaces[f'street {i+1}']=p0
aprons={}
for b in buildings:
 name=b['id']
 if name[:1] in 'MW' and name[1]!='1':
  y=-16-10*(int(name[1])-1)-1.50
  aprons[name]=box(b['left'],b['front'],b['right'],y)
aprons['M3b']=box(-58.02,-43.67,-55.92,-37.5)
aprons['M1 side']=box(-59,-18.8,-57.8,-17)
for key,poly0 in aprons.items():workfaces['sill '+key]=poly0
roofs=unary_union([b['roof_plan']for b in buildings]+[shade,porch,shophood]+[box(*ex['bounds'])for ex in extras.values()])
# No cut and fill past the walk spur. Turf shoulders 0.65 m either side of paths.
floorzone=unary_union([p0 for p0 in workfaces.values()])
disturbed=unary_union([roofs.buffer(.40),floorzone.buffer(.65)])
# List every component intersecting an actual working footprint or its feathering band.
def overlay():
 actions=[]
 for k in ['SykaiGardens','SykaiStones','SykaiPlots']:
  for n0,pol,zz in mesh[k]:
   if pol.intersects(disturbed):
    task='trim garden wall' if k=='SykaiGardens'else 'omit or re-seat shore stone'if k=='SykaiStones'else 'trim plot edge'
    actions.append([n0,task,round(pol.centroid.x,3),round(pol.centroid.y,3),0])
 for i,k,tp,r in bushes:
  if tp.distance(disturbed)<=r:
   actions.append([f'PortPreserve.csv:{i} / {k}','withhold overlapping shrub',round(tp.x,3),round(tp.y,3),round(r,3)])
 return actions
actions=overlay()
def roundmetric(x):return round(float(x),4)
def csvout(name,header,rows):
 with datafile(name).open('w',encoding='utf-8',newline='')as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
def jsonout(name,data):datafile(name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def marks():
 # Full cross-level checks use both shoulders as well as the track centre.
 dense=np.linspace(0,length,4001)
 xy=xy_at(dense)
 ds=np.gradient(xy,dense,axis=0);ds/=np.linalg.norm(ds,axis=1)[:,None]
 normal=np.stack([-ds[:,1],ds[:,0]],axis=1)
 dz=profile(dense)
 sweep=[]
 for i in [-2,-1,0,1,2]:
  x,y=(xy+normal*i).T
  u,v=bank(x,y); target=G(np.stack([v,u],axis=1))
  sweep.extend((dz-target).tolist())
 rawd=np.gradient(p,s,axis=0);rmin=1/np.linalg.norm(np.gradient(rawd,s,axis=0),axis=1).max()
 grad=profile(dense,1)
 data=dict(sample_count=len(dense),centre_m=roundmetric(length),uphill_tie_uvz=ridge[-1,1:4].tolist(),uphill_tie_bank_tangent=coords([[(ridge[-1,1]-ridge[-2,1]),(ridge[-1,2]-ridge[-2,2])]])[0],tie_grade_pct=roundmetric(100*profile(0,1)),max_descent_pct=roundmetric(-100*grad.min()),max_climb_pct=roundmetric(100*grad.max()),min_curve_radius_m=roundmetric(rmin),grade_mismatch_at_crossings_m=max([roundmetric(abs(roadz(c['y'])-c['z']))for c in crosses]),peak_cut_m=roundmetric(-min(sweep)),peak_fill_m=roundmetric(max(sweep)),pack_width_m=4,pack_free_height_m=4,turn_diameter_m=11,road_edge_to_eave_m=roundmetric(access.distance(roofs)),near_eave=min([(roundmetric(access.distance(b['roof_plan'])),b['id'])for b in buildings]),turn_contained_within_quay=quay.covers(turn),landing_clearances_m={a:roundmetric(disturbed.distance(geom))for a,geom in [('Kastellion & gear',gates),('west stage',stages[0]),('east stage',stages[1]),('chain axis',chain),('Prospect proxies',unary_union([p for i,k,p in standins])),('SykaiPlots',unary_union([p for i,p,zz in mesh['SykaiPlots']]))]},nearest_roof_to_fort_m=roundmetric(roofs.distance(fort)),nearest_roof_to_west_stage_m=roundmetric(roofs.distance(stages[0])),min_roof_separation_m=min(roundmetric(b['roof_plan'].distance(c['roof_plan']))for b,c in combinations(buildings,2)),closest_tree_stem_to_work_m=min((roundmetric(p0.distance(disturbed)),i)for i,k,p0,r in trees),closest_tree_reserve_to_pack_m=min((roundmetric(p0.distance(access)-r),i)for i,k,p0,r in trees),trees_for_review=[dict(row=i,key=k,x=roundmetric(p0.x),y=roundmetric(p0.y),offset=roundmetric(p0.distance(disturbed)-r),hard=roundmetric(min(p0.distance(roofs),p0.distance(floorzone))-r)) for i,k,p0,r in trees if p0.distance(disturbed)<r],min_stairs_to_roof_m=roundmetric(walk.distance(roofs)),masks=dict(Counter(t[1]for t in actions)),footprints=len(buildings),retained_stages=len(mesh['SykaiStages']),retained_homes=len(standins),retained_trees=len(trees),cross_route_wall_intersections=[(c['id'],b['id'])for c,segment in zip(crosses,crossplan)for b in buildings if segment.intersection(b['wall_plan']).area>.001],opening_issues=[],wall_cut_fill=[])
 for b in buildings:
  for o in openings:
   if o['kit']!=b['kit']:continue
   span=b['width']if o['face'].endswith('Y')else b['depth']
   if abs(o['offset'])+o['clear_width']/2+.45>span/2 or o['head_or_spring']+o['arch_radius']+.15>b['eaves']:data['opening_issues'].append([b['id'],o['kind']])
  a=shp.segmentize(b['wall_plan'],.5)
  cuts=[b['ffl']-L(x,y)for x,y in a.exterior.coords]
  data['wall_cut_fill'].append([b['id'],roundmetric(min(cuts)),roundmetric(max(cuts))])
 return data
audit=marks()
if __name__=='__main__':
 print(json.dumps(audit,indent=1,ensure_ascii=False))



def export_road():
 ticks=np.linspace(0,length,108)
 csvout('PackLane.csv',['bank_u_m','bank_v_m','elevation_above_game_sea_m'],[(roundmetric(u),roundmetric(v),roundmetric(z0))for (u,v),z0 in zip([bank(*q)for q in xy_at(ticks)],profile(ticks))])
 csvout('PackSetout.csv',['from_ridge_end_m','x_m','y_m','bank_u_m','bank_v_m','design_z_m','grade_pct','terrain_z_m','fill_positive_m'],[[roundmetric(t),roundmetric(x),roundmetric(y),*pt(*bank(x,y)),roundmetric(profile(t)),roundmetric(100*profile(t,1)),roundmetric(L(x,y)),roundmetric(profile(t)-L(x,y))]for t,(x,y)in zip(sample,rxy)])
if __name__=='__main__':export_road()
def export_site():
 def uvpoly(g):
  return [[[round(float(x),5),round(float(y),5)]for x,y in [bank(*p0)for p0 in loop]] for loop in outlines(g)]
 obj=dict(units='bank metres, U right, V seaward, Z model sea',origin_bank=[-72,-42],yaw=28,main_roofs={b['id']:uvpoly(b['roof_plan'])[0]for b in buildings},walls={b['id']:uvpoly(b['wall_plan'])[0]for b in buildings},extra_roofs={k:uvpoly(box(*v['bounds']))[0]for k,v in extras.items()},shade=uvpoly(shade)[0],porch=uvpoly(porch)[0],cooper=uvpoly(shophood)[0],quay=uvpoly(quay)[0],turn=uvpoly(turn)[0],wharf=uvpoly(jetty)[0],hull_slip=uvpoly(slip)[0],stair=uvpoly(walk)[0],flights=[uvpoly(box(c['left'],c['top_y'],c['right'],c['first_y']))[0]for c in street],streets=[uvpoly(p0)[0]for p0 in crossplan],silk=uvpoly(silk)[0],top_link=uvpoly(trail)[0],crossing_link=uvpoly(shorewalk)[0],footpaths=[uvpoly(g)[0]for g in [westpath,drywalk,*westcourts]],drycourt=uvpoly(dry)[0],pack=uvpoly(road)[0],preserve_fort=uvpoly(fort)[0])
 jsonout('BankFootprints.json',obj)
if __name__=='__main__':export_site()
# Illustrative walking turn. Centreline and swept rectangle checked at 541 poses.
def turn_case():
 t=np.linspace(0,1,181)
 start=curve([[0,-6.30],[0,-3.15],[3.6,-3.15],[3.6,0]],t)
 arc=np.stack([3.6*np.cos(pi*t),3.6*np.sin(pi*t)],axis=1)
 path=np.vstack((start,arc[1:],start[::-1][1:]*[-1,1]))+np.array([-45.6,-5.7])
 directions=np.gradient(path,axis=0);yaw=np.degrees(np.arctan2(directions[:,1],directions[:,0]))
 env=unary_union([rotbox(x,y,2.6,1.50,b0)for(x,y),b0 in zip(path,yaw)])
 d0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];dd=np.gradient(path,d0,axis=0)
 radius=1/np.linalg.norm(np.gradient(dd,d0,axis=0),axis=1).max()
 return path,yaw,env,radius
turnxy,turnyaw,turnenv,turnradius=turn_case()
