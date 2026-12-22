"""Plan envelopes of the existing leaves, checked against revised neighbours and routes."""
from streets import *
def leaf_records():
 result=[]
 for o in openings_world():
  tag=o['tag'];kind=o['kind'];shutter=kind=='shutter'
  if kind not in ('door','shutter','side entry'):continue
  a,b=np.asarray(o['ends'])
  face0=o['face']
  if face0.endswith('X'):a,b=b,a
  tangent=(b-a)/o['width']
  normal0={'+X':(1,0),'-X':(-1,0),'+Y':(0,1),'-Y':(0,-1)}[face0]
  normal=np.array(rot(*normal0,anchors[tag][2]))
  doub=kind!='door';limit=(175 if o['sill']-by[tag]['ffl']<3 else 125)if shutter else 90
  span=o['width']/(2 if doub else 1)-(.006 if shutter else .007 if doub else .014)
  for r0 in ([0,1]if doub else [1 if tag=='M1'else 0]):
   hinge=(b if r0 else a)+normal*(.045 if shutter else .03-o['depth'])
   u=tangent*(-1 if r0 else 1)
   v=normal*(1 if shutter else -1)
   poly=Polygon([hinge]+[hinge+span*(cos(t)*u+sin(t)*v)for t in np.linspace(0,radians(limit),limit+1)]).buffer(.077)
   others=unary_union([g for k,g in shells.items()if k!=tag])
   result.append((tag,kind,face0,r0,pt(*hinge),limit,o['sill'],o['head'],poly,poly.distance(others)))
 return result
leafs=leaf_records()
low=unary_union([p for k,kind,face0,i,t,limit,s,h,p,d in leafs if kind=='shutter'and s-by[k]['ffl']<3])
def swing_checks():
 rows=[];dist0=[];d1=[]
 for k,kind,face0,i,t,limit,s,h,p,d in leafs:
  rows.append([k,kind,face0,i,*t,limit,roundmetric(s),roundmetric(h),roundmetric(d),roundmetric(p.distance(walk)),roundmetric(p.distance(access)),roundmetric(p.distance(trail)),roundmetric(p.distance(rigids))])
  dist0.append(d)
  if kind=='shutter'and s-by[k]['ffl']<3:d1.append((p.distance(rigids),k))
 return rows,min(dist0),min(d1)
if __name__=='__main__':
 a,b,c=swing_checks()
 print(len(a),b,c)
 for j in a:
  if min(j[-4:-1])<.2 or j[-1]<.07:print(j)
 print('low',low.intersection(public).area)
 for o in doors:
  if low.distance(o['landing'])<.5:print('approach near low',o['tag'],low.distance(o['landing']))
 print('net',[(o['tag'],o['kind'])for o in doors if not max(shp.get_parts(public.difference(low).buffer(-.4)),key=lambda g:g.area).covers(Point(*aim(o)))])
