"""Issue 2. Rigid transforms of fourteen unchanged building modules in drawing metres."""
from basis import *
from shapely.affinity import rotate,translate
from shapely.geometry import MultiPolygon,MultiLineString,GeometryCollection
from shapely.ops import nearest_points
from shapely import set_precision
# Angle is clockwise in the quay drawing where +Y points down the page.
# x,y are target plan-centre anchors, not offsets. Floor heights are preserved.
anchors={
'M1':(-53.4,-20.60,0,'Quay datum and the linen canopy'),
'M2':(-53.49,-31.45,14,'Face the stair below the landing'),
'M3':(-52.52,-42.38,12,'Follow the lower carrier court'),
'M4':(-53.36,-51.20,7,'Turn toward the old path'),
'W1':(-69.56,-19.35,11,'Open the bench to the hull slip'),
'W2':(-69.27,-30.65,-14,'Catch stair trade at the inside bend'),
'W3':(-70.42,-40.95,-16,'Follow the western runnel'),
'W4':(-69.8,-52.65,20,'Follow the old garden gate'),
'B1':(-80.7,-18.80,0,'Fixed keel and launch skids'),
'B2':(-85.30,-35.58,-23,'Face into the repair court'),
'B3':(-84.10,-49.38,11,'Follow the upper garden wall'),
'S1':(-33.16,-54.50,-18,'Follow the dry shoulder'),
'S2':(-19.03,-46.72,21,'Shelter the hanging cloth'),
'T1':(-103.20,-24.52,-21,'Face the isolated shingle access')}
def T(tag,x,y):
 a,b=by[tag]['centre_xy'];tx,ty,r,_=anchors[tag];u,v=rot(x-a,y-b,r)
 return (u+tx,v+ty)
def G2(tag,geom):
 a,b=by[tag]['centre_xy'];tx,ty,r,_=anchors[tag]
 if (tx,ty,r)==(a,b,0):return geom
 return translate(rotate(geom,r,origin=(a,b)),tx-a,ty-b)
def rel(tag,x,y):
 a,b=by[tag]['centre_xy'];return T(tag,x+a,y+b)
def ring(g):return [tuple(p) for p in list(g.exterior.coords)[:-1]]
def corners(tag):
 b=by[tag]
 return [T(tag,*p)for p in quad(b['left'],b['front'],b['right'],b['rear'])]
def points(tag,ps):return [T(tag,x,y)for x,y in ps]
def fore(tag,dx=0,off=0):return rel(tag,dx,by[tag]['depth']/2+off)
def arr(ps):return [[round(float(t),6)for t in p]for p in ps]
def shellbound(tag):
 gs=[by[tag]['roof_plan']]
 if tag=='W1':gs.append(shophood)
 if tag=='M1':gs.extend([shade,porch])
 if tag in extras:gs.append(box(*extras[tag]['bounds']))
 return unary_union(gs)
def openings_world():
 result=[]
 for b in buildings:
  tag=b['id']
  for j,o in enumerate(openings):
   if o['kit']!=b['kit']:continue
   fx=o['face'];u=o['offset'];w=o['clear_width'];t=b['wall']if o['sill']<3 else b['upper_wall'];sg=1 if fx[0]=='+'else -1
   m=b['depth']*.5 if fx[1]=='Y'else b['width']*.5
   if tag in ['M2','W3']and fx=='+Y' and o['sill']>3:
    ex=extras[tag];m+=ex['bounds'][3]-ex['bounds'][1];t=.18
   d=.95 if o['kind']=='side entry' else 1.20
   def F(k,v):
    return rel(tag,k,sg*(m+v))if fx[1]=='Y'else rel(tag,sg*(m+v),k)
   points2d=[F(u-w*.5,0),F(u+w*.5,0)]
   poly=Polygon(points2d+[F(u+w*.5,d),F(u-w*.5,d)])if o['sill']==0 else None
   result.append(dict(tag=tag,num=j,kind=o['kind'],face=fx,ends=points2d,centre=F(u,0),outer=F(u,d),width=w,sill=b['ffl']+o['sill'],head=b['ffl']+o['head_or_spring']+o['arch_radius'],depth=t,landing=poly))
 return result
shells={tag:G2(tag,shellbound(tag))for tag in by}
walls={tag:G2(tag,b['wall_plan'])for tag,b in by.items()}
doors=[o for o in openings_world()if o['landing'] is not None]
E={tag:G2(tag,box(*ex['bounds']))for tag,ex in extras.items()}
hood=G2('W1',shophood)
roofs=unary_union(list(shells.values()))
roof1=unary_union([shellbound(tag) for tag in by])
allwalls=unary_union(list(walls.values()))
fixed=unary_union([walk,access,jetty,slip])
def diag():
 print('tag  LL   LR   UR   UL ; nearest stair, lane, roof, upper trail')
 for k,g in shells.items():
  print(f'{k} ',np.round(corners(k),2).tolist(),'\n ',round(walk.distance(g),3),round(access.distance(g),3),min((round(v.distance(g),2),t)for t,v in shells.items()if t!=k),round(g.distance(trail),2))
  if g.intersects(walk)or g.intersects(access):print('BAD stair/road')
  for i,n,cp,r in trees:
   if cp.distance(g)<r+.4:print('TREE',i,cp.distance(g)-r)
 for o in doors:
  k=o['tag'];g=o['landing']
  for n in by:
   if n!=k and g.distance(walls[n])<.2:print('conflict',k,n)
 print('unchanged B1',by['B1']['centre_xy'])
if __name__=='__main__':diag()
