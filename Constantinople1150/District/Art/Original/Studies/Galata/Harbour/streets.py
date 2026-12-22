"""Tapered paving and level joins for the working quarter. XY in quay drawing metres."""
from layout import *
# West drain aisle. Constant levels across the four entry mouths to the west and east.
joints=[(-75.80,-13.50,1.84),(-75.80,-16,1.84),(-75.70,-24.80,2.68),(-75.70,-27.20,2.68),(-77.47,-34.45,3.52),(-77.47,-36.72,3.52),(-77.49,-44.02,4.36),(-77.49,-46.24,4.36),(-77.05,-55.95,5.20),(-77.05,-58.00,5.20)]
def west_edge(i,sign=1):return(joints[i][0]+sign*1.10,joints[i][1])
weststrip=Polygon([west_edge(i,-1)for i in range(len(joints))]+[west_edge(i,1)for i in reversed(range(len(joints)))])
def west_height(x,y):
 return float(np.interp(y,[a[1]for a in joints[::-1]],[a[2]for a in joints[::-1]]))
def flat(f):return lambda x,y:f
def edge(z0,sign=1):
 def at(x,y):
  # Southern shore plan has X increasing right. Transitions stay inside the public lane.
  distance=(x+47.6)*(-1)if sign==1 else x+43.6
  t=max(0,min(1,1-distance/1.4))
  return z0*(1-t)+roadz(y)*t
 return at
patches={}
def deck(k,poly,height,use):
 if not hasattr(poly,'geom_type'):poly=Polygon(poly)
 assert poly.is_valid,(k,shp.is_valid_reason(poly))
 patches[k]=(set_precision(poly,.000001),flat(height)if isinstance(height,(float,int))else height,use)
def front(tag):return corners(tag)[:2]
wl,wr=front('W1')
# The rear edge of the quay meets the angled W1 face only. No work on the seaward edge.
landing=Polygon(quayfront+[(-18,-7.4),(-35,-7.4),(-43.23,-10.8),(-43.6,-16),(-47.6,-16),(-47.6,-17),(-57.8,-17),(-57.8,-18.8),(-59,-18.8),(-59,-16),(-64,-16),(-64,-17),wr,wl,west_edge(1),west_edge(0),(-76.80,-13.50)])
landing=landing.difference(road)
deck('Q',landing,lambda x,y:edge(1.84)(x,y)if x<=-47.6 and y<-16 else 1.84,'Original quay with tapered inner seam')
deck('D',weststrip,west_height,'Foot lane beside the drain')
deck('B1 apron',box(-84.5,-11.6,-76.90,-9.80).difference(slip),1.84,'Flanks of the slip')
# Retain the apron and a through connection only on the east side of the skids.
deck('B1 floor',walls['B1'],1.84,'Open hull shed floor')
deck('S2 floor',walls['S2'],4.36,'Open cloth gallery floor')
deck('D0',box(-76.90,-13.50,-76.80,-9.80),1.84,'Narrow construction seam')
deck('W2 yard',[west_edge(2),west_edge(3),*front('W2'),(-64,-27.50),(-64,-24.25),(-69.2,-24.32)],2.68,'Chandler and stave exchange')
deck('W3 yard',[west_edge(4),west_edge(5),*front('W3'),(-64,-37.42),(-64,-34.60),(-68.90,-34.78)],3.52,'Loft and tally ledge')
deck('W4 yard',[west_edge(6),west_edge(7),(-75.65,-49.25),*front('W4'),(-64,-47.60),(-64,-44.68),(-67.5,-45.64),(-73.9,-44.50)],4.36,'Domestic forecourt')
deck('W back',[west_edge(8),west_edge(9),(-64,-57.5),(-64,-54.60),(-68,-55),(-72.70,-56.50)],5.20,'Rear path')
deck('M2 yard',[(-59,-24.70),(-59,-27.85),*front('M2'),(-49.10,-27.2),(-47.6,-27.20),(-47.6,-24.80),(-49.10,-24.80),(-55,-24.94)],edge(2.68),'Lodging and covered threshold')
l3=ring(E['M3']);e3=points('M3',[(-58.02,-39.90),(-58.02,-43.67),(-55.92,-43.67)])
deck('M3 yard',[(-59,-34.78),(-59,-37.5),(-58.55,-37.85),*e3,*front('M3'),(-49,-37.20),(-47.6,-37.20),(-47.6,-34.80),(-49,-34.80),(-55.90,-35.53)],edge(3.52),'Twine bench and rope turn')
deck('M4 yard',[(-59,-45.18),(-59,-47.67),*front('M4'),(-49,-47.20),(-47.6,-47.20),(-47.6,-44.80),(-49,-44.80),(-55.38,-45.95)],edge(4.36),'Inn forecourt')
deck('M back',[(-59,-54.70),(-59,-57.50),(-53.90,-57.24),(-49,-57.2),(-47.6,-57.20),(-47.6,-54.80),(-49,-54.80),(-54.50,-54.62)],edge(5.20),'Orchard link to the carrier road')
bl,br=front('B2')
deck('B2 yard',[bl,br,(-79.44,-35.10),west_edge(5,-1),west_edge(4,-1),(-78.72,-31.06),(-81.82,-29.61),(-87.95,-27.36),(-89.05,-28.98)],3.52,'Dry spar yard')
deck('B3 yard',[*front('B3'),(-79.75,-46.10),west_edge(7,-1),west_edge(6,-1),(-83.23,-42.75),(-89.02,-43.97)],4.36,'Shipwright loft')
sl,sr=front('S1')
s2l,s2r,s2br,s2bl=corners('S2')
deck('Silk',[(-43.60,-47.20),(-42.20,-47.20),sl,sr,(-23.80,-52.40),s2bl,s2l,(-28.72,-40.50),(-36.70,-41.20),(-39.35,-44.80),(-43.60,-44.80)],edge(4.36,-1),'Clean silk court')
deck('T1 yard',G2('T1',dry),2.15,'Hide racks')
# Short path from hide yard to the western corner of the spar court.
v0=fore('T1',3.05,4.95)
v1=(-93.80,-24.04);v2=(-91.98,-27.38)
v3=(-87.33,-28.87)
hide_axis=LineString([v0,v1,v2,v3])
def hide_level(x,y):
 D=hide_axis.project(Point(x,y));return 2.15+1.37*np.clip((D-2.28)/(hide_axis.length-4.14),0,1)
deck('Hide path',hide_axis.buffer(1.0,cap_style='flat').difference(patches['T1 yard'][0]).difference(patches['B2 yard'][0]),hide_level,'Peripheral service path')
deck('Hitch strip',box(-48.65,-33.1,-47.60,-28.9),lambda x,y:roadz(y),'New landing for old carrier rail on the verge')
def stepheight(x,y):
 z0=1.84
 for st in street:
  if y<st['first_y']-.000003: z0=st['lower']+.14*min(6,1+int((st['first_y']-y+.000001)/.38))
 return z0
def diagram():
 for k,(g,zf,n)in patches.items():
  a=g.intersection(allwalls)
  if a.area>.0001 and k not in ('B1 floor','S2 floor'):print('wall overlap',k,a.area,[(n,g.intersection(w).area)for n,w in walls.items()if g.intersection(w).area>.0001])
  for o,geo in [('road',road),('stair',walk),('upper',trail)]:
   if geo.intersection(g).area>.00001:print('cut',k,o,geo.intersection(g).area)
 for k,k2 in combinations(patches,2):
  g=patches[k][0];v=patches[k2][0]
  if g.intersection(v).area>.00001:print('common',k,k2,g.intersection(v).area)
  elif g.distance(v)<.00001:print('meet',k,k2,round(g.intersection(v).length,2))
 for i,k,tp,r in trees:
  for nm,(g,zf,n)in patches.items():
   if g.distance(tp)<r+.65:print('tree',i,nm,round(g.distance(tp)-r,3))
 area=unary_union([g for g,z,n in patches.values()])
 for o in doors:
  g=o['landing'];d0=g.difference(area);x,y=o['outer'];n=o['tag']
  print(n,o['kind'],'loss',round(d0.area,2),np.round(o['outer'],2).tolist(),min((round(g.distance(r),2),k)for k,r in walls.items()if k!=n))
 print('W1 canopy',list(hood.exterior.coords));print('hide',list(hide_axis.coords),hide_axis.length)
 print('area',unary_union([area,walk,road,jetty,trail,turn]).geom_type)
if __name__=='__main__':diagram()
# Remove coincident patches along the two retained foot links. Collar at landing height.
shorewalk=shorewalk.difference(landing)
trail=trail.difference(walk)
trailz=5.20+(L(-73,y0)-5.20)*np.maximum(0,trail_s-2.10)/(trail_s[-1]-2.10)
def shorez(x,y):
 a0=np.interp(x,[-18,-13,-9.6],[w[2]for w in walkmarks])
 return float(np.clip(a0,walkmarks[2][2],1.84))
def trailheight(x,y):return float(np.interp(LineString(trailxy).project(Point(x,y)),trail_s,trailz))
def pierheight(x,y):return 1.84-.10*min(5.2,max(0,y-4.0))
def aim(o):
 # Two staggered columns at M1. Approach toward the porch span, 850 mm right of centre.
 x,y=o['outer'];return (x+.85 if o['kind']=='porters bay'else x,y)
# The original straight cheeks would encroach on the new mouths. Return 120 mm before each opening.
cheek_rows=[]
for prefix,xlo,xhi,xinner in [('W',-64.30,-64,-64),('M',-59,-58.70,-59)]:
 y0=-18.80
 for m in ['2 yard','3 yard','4 yard',' back']:
  poly=patches[prefix+m][0]
  mouth=LineString([(xinner,-58),(xinner,-18.8)]).intersection(poly)
  outer=poly.intersection(box(xlo,-58,xhi,-18.8))
  ymin=outer.bounds[1];ymax=outer.bounds[3]
  cheek_rows.append([prefix,xlo,xhi,round(y0,3),round(ymax+.12,3),round(mouth.bounds[3],3),round(mouth.bounds[1],3)])
  y0=ymin-.12
cheeks=unary_union([box(x0,y1,x1,y0)for side,x0,x1,y0,y1,m0,m1 in cheek_rows])
# Relocate existing light work into the new wedges. Keep foreground boatwork and frame intact.
def nearfront(tag,side,depth,w,h):
 return rotbox(*fore(tag,side,depth),w,h,anchors[tag][2])
pockets={
 'staves':('W3 yard',nearfront('W3',2.30,1.40,2.15,.82),'Hoops and stave returns'),
 'bench':('M4 yard',nearfront('M4',1.75,1.34,2.20,.68),'Low bench outside inn'),
 'blocks':('B3 yard',nearfront('B3',-3.36,.78,1.18,.69),'Adze blocks under eave'),
 'twine':('M3 yard',nearfront('M3',-4.40,-1.27,1.06,.59),'Reeling table under lean-to')}
racks2={'silk':[[[-36.10,-44.68],[-30.87,-46.38]],[[-34.85,-42.81],[-29.62,-44.51]]],'hide':[points('T1',racks['hide'][0])]}
post_centres={'W1':points('W1',canopy['cooper']['posts']),'M1':canopy['posts']+canopy['porch']['posts'],'M3':points('M3',extras['M3']['posts']),'W4':points('W4',extras['W4']['posts'])}
post_centres.update({k:points(k,l)for k,l in posts.items()})
boats={'Coaster':(-57.72,11.55,-.52,0,2.7,9.4),'Skiff':(-65.60,9.60,-.16,-degrees(.22),1.28,3.90),'SkiffRepair':(-73.10,-6.20,2.34,-degrees(.32),1.28,3.90),'NewHull':(-80.70,-18.90,2.50,0,2.75,9.20)}
marine={name:rotbox(x,y,w+.40,h+.40,a) for name,(x,y,z0,a,w,h)in boats.items()}
staging={'hitch':box(-48.60,-32.90,-47.90,-29.10),'repair':box(-75.9,-9.3,-69.05,-3.88),'loading':box(-54.64,-14.94,-52.76,-10.90),'hoops':box(-71.75,-12.94,-67.05,-11.7),'hoist reserve':box(-83.9,-21.75,-82.60,-18.70)}
screens={k:G2(k,box(by[k]['left'],by[k]['rear']+.05,by[k]['right'],by[k]['rear']+.17))for k in ('B1','S2')}
rigids=unary_union(list(marine.values())+list(staging.values())+list(screens.values())+[Point(p).buffer(.14) for p in pier['posts']]+[Point(*p0).buffer(.14 if tag not in ('S2','B1')else .30)for tag,ps in post_centres.items()for p0 in ps]+[LineString(pair).buffer(.50)for o in racks2.values()for pair in o]+[g for name,g,u in pockets.values()])
# Physical passage is measured on the union, after subtracting accessories.
def merge(gs):return shp.union_all([set_precision(g,.000001)for g in gs],grid_size=.000001)
paving=merge([p0[0]for p0 in patches.values()]+[walk,jetty,access,shorewalk,trail])
public=set_precision(paving.difference(rigids),.000001)
work=unary_union([staging['hitch'].buffer(.10),roofs.buffer(.40),paving.buffer(.65),slip.buffer(.65)])
def swept(radius=.4):
 parts=list(shp.get_parts(public.buffer(-radius)))
 return max(parts,key=lambda pp:pp.area)
if __name__=='__main__':
 print('effective radius tests')
 for margin in [.35,.40,.45,.50,.55,.60,.65]:
  shape=swept(margin);print(margin,len(list(shp.get_parts(public.buffer(-margin)))),[o['tag']for o in doors if shape.distance(Point(o['outer']))>1e-5])
 for name,(k,g,u)in pockets.items():print(name,g.difference(patches[k][0]).area)
 print('tight',min((g.distance(Point(o['outer'])),o['tag'])for g in [rigids]for o in doors))
 print('q',paving.geom_type,[(i,work.distance(tp)-r)for i,n,tp,r in trees if work.distance(tp)<r+.1])
