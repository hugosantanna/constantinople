"""Measured orthographic axonometric illustration drawn entirely as SVG paths."""
from elevations import *
from levels import stair_poly
from audit import actions
sct=20.0;ca=cos(radians(23));sa=sin(radians(23));sb=sin(radians(34));cb=cos(radians(34))
def P(x,y,z):
 x=x+61.5;y=y+20
 return 1158+sct*(ca*x+sa*y),1005+sct*(sb*(-sa*x+ca*y)-cb*z)
def patch(ps,f,c=ink,w=1.05,op=1):
 d.poly([P(*p0)for p0 in ps],f,c,w,op=op)
def loop(ps,z,f,c=ink,w=1.05,op=1):
 patch([(x,y,z(x,y)if callable(z)else z)for x,y in ps],f,c,w,op)
def stroke(a,b,c=ink,w=1.4):d.line(*P(*a),*P(*b),c,w)
def outline(g,z,f,c=ink,w=1.2,op=1):
 for ps in outlines(g):loop(ps,z,f,c,w,op)
def hull(a,r,c,m):
 v=np.linspace(0,pi,27)
 side=[(a+r*1.73*sin(t),c-m*cos(t))for t in v]+[(a-r*1.73*sin(t),c-m*cos(t))for t in v[::-1]]
 loop(side,.35,'#aa764d',wood,1.9);loop([(a+.86*(x-a),c+.9*(y-c))for x,y in side],.41,'#70432f',ink,1.2)
 for k in np.linspace(-.73,.73,5):
  w=r*1.36*sqrt(1-k*k)
  stroke((a-w,c+k*m,.45),(a+w,c+k*m,.45),stone,2.9)
def six():
 global d
 d=Sheet('06','The turn above the quay','The cooper faces the slip. The chandler and loft follow the west drain, opening the work space in front of the stair.','Massing study')
 d.clip(63,212,2272,1354);d.rect(63,212,2272,1354,'#f3eddb')
 # Low water is a tracing of the game contour through the focus area.
 us=np.linspace(-160,8,231);vs=[]
 for x in us:
  a,b=-19,17
  for j in range(9):
   mid=.5*(a+b)
   if L(x,mid)<0:b=mid
   else:a=mid
  vs.append((x,mid))
 waterps=[P(x,y,0)for x,y in vs]+[(2350,1900),(60,1900)]
 d.poly(waterps,water,sea,1);d.poly(waterps,'url(#water)',clear)
 for k in [1.6,2.1,3.2,8.1]:d.lines([P(x,y+k,0)for x,y in vs],white,1.85,'28 9',.74)
 for j,ident in enumerate(['SykaiStones','SykaiGardens']):
  for k,g,zz in mesh[ident]:
   if k not in [a[0]for a in actions] and -115<g.centroid.x<-14 and -75<g.centroid.y<8:outline(g,zz[1],grey2,wood,.65)
 # Existing ground tracks.
 seg=np.array([loc(-128,-149),loc(-4,-77)])
 d.lines([P(x,y,L(x,y))for x,y in seg],stone,41)
 d.lines([P(x,y,z)for (x,y),z in zip(trailxy,trailz)],stone,32)
 rng=random.Random(127)
 for i,k,tp,r in bushes:
  if -118<tp.x<-16 and -79<tp.y<-29 and not any(row[0].startswith('PortPreserve.csv:'+str(i)+' ') for row in actions):
   x,y=P(tp.x,tp.y,L(tp.x,tp.y));d.circ(x,y-r*1.5,r*3.45,lichen,leaf,.73)
 # The quay edge, new slip and landing are separate pieces.
 for p0,p1 in zip(quayfront,quayfront[1:]):
  patch([(*p0,-.08),(*p1,-.08),(*p1,1.84),(*p0,1.84)],'#b39471',ink,1.3)
  patch([(*p0,-.08),(*p1,-.08),(*p1,1.84),(*p0,1.84)],'url(#stone)',clear)
 outline(landing,1.84,'#e6d4ad',wood)
 for y in np.arange(4,15.19,.31):
  z=lambda v:1.84-max(0,min(5.2,v-4))*.10
  patch([(u,v,z(v))for u,v in quad(-63.10,y,-59.90,min(y+.30,15.2))],'#ae7e55',wood,.6)
 for x,y in pier['posts']:stroke((x,y,0),(x,y,z(y)+.4),wood,4.5)
 sk=lambda x,y:1.84-(y+11.6)*3.44/19.4
 outline(box(-83.3,-11.60,-78.1,-1.22),sk,'#ceb995',wood)
 for x in slipway['rail_centres_x']:stroke((x,-11.60,1.84),(x,-1.22,0),wood,4.4)
 for a in quayfront[1:-1]:stroke((*a,1.84),(*a,2.19),wood,4.5)
 hull(-57.72,.79,11.55,4.7)
 # Plateaux and back lane.
 for n,(g,z0,u)in patches.items():
  if n!='Q':outline(g,z0,'#e8d8b7',wood,.75)
 outline(trail,trailheight,stone,wood,.75)
 outline(shorewalk,shorez,stone,wood,.75)
 for k,(n,g,u)in pockets.items():
  z=patches[n][1](*g.centroid.coords[0])
  for a,b0 in zip(list(g.exterior.coords),list(g.exterior.coords)[1:]):patch([(*a,z),(*b0,z),(*b0,z+.58),(*a,z+.58)],wood,wood)
  outline(g,z+.58,honey,wood)
 route=sample[sample>81][::3]
 lane=[(*v,float(profile(t)))for v,t in zip(xy_at(route),route)]
 patch([(x+2,y,z)for x,y,z in lane]+[(x-2,y,z)for x,y,z in lane[::-1]],'#deb87b',clear)
 for k in [-2,2]:d.lines([P(x+k,y,z)for x,y,z in lane],wood,1.3)
 outline(turn,1.84,'#e7c891',wood,.85)
 ys=stair_poly()[:-1]+[(-16,1.84)]
 for (u,h),(v,k)in zip(ys,ys[1:]):
  patch([(-64,u,h),(-59,u,h),(-59,v,k),(-64,v,k)],'#f3dfb8'if v>u else '#b89b77',wood,.92)
 for m,b in [('silk',4.36),('hide',2.15)]:
  for aa,cc in racks2[m]:
   h=racks[m+'_height'];a=np.array(aa);c=np.array(cc)
   for p0 in [a,c]:stroke((*p0,b),(*p0,b+h),wood,2.6)
   stroke((*a,b+h-.05),(*c,b+h-.05),wood,2.7)
   for j in range(4):
    w=a+(c-a)*(.06+j*.23);v=w+.19*(c-a)
    patch([(*w,b+h-.05),(*v,b+h-.05),(*v,b+.57),(*w,b+.48)],(tile if j<2 else och)if m=='silk'else stone,wood,.7)
 # Keep the inherited second skiff and the quay repair at their original angles.
 for k in ['Skiff','SkiffRepair']:
  x,y,z0,angle,w,h=boats[k];z0+=.4
  def at(u,v,h0=0.):
   a,c=rot(u,v,angle);return x+a,y+c,z0+h0
  for f,sc in [(wood,1),('#784831',.81)]:patch([at(w*sc*cos(t)*.5,h*sc*sin(t)*.5)for t in np.linspace(0,tau,38)],f,ink,1.4)
  for t in [-.23,0,.23]:stroke(at(-w*.38,t*h),at(w*.38,t*h),stone,1.7)
 # Draw from the inland workshops towards the water.
 for tag in ['S2','S1','M4','W4','M3','M2','W3','B3','W2','B2','M1','W1','B1','T1']:
  facade(d,tag,P,23,34,sct)
 for i,k,tp,r in trees:
  if -97<tp.x<-15 and -33<tp.y<-5:
   x,y=P(tp.x,tp.y,L(tp.x,tp.y))
   d.line(x,y,x,y-40,wood,5)
   rng=random.Random(i)
   for j in range(7):
    u=x+cos(j*2.33)*r*6.4;v=y-r*11+sin(j*2.33)*r*4.8-j*3
    d.circ(u,v,r*rng.uniform(5.7,8.4),['#88a17c','#9fab7b','#7f9464','#bbc28c'][j%4],leaf,.85)
 for i,(x,y,h)in enumerate([(-60.8,-12,1.84),(-62.1,-11.6,1.84),(-60.4,-25,2.68),(-63.1,-33,3.52),(-62.4,-54,5.20),(-49,-8,1.84),(-68,-14,1.84),(-55,-11.7,1.84),(-61.9,12,1.32),(-34,-41,4.36),(-45,-34,3.36),(-45.2,-47,4.44),(*T('T1',-103,-12.7),2.15),(-76.1,-10.20,1.84),(-65.1,-10,1.84)]):
  human(d,*P(x,y,h),sct*cb,[ink,clay,teal,wood][i%4])
 horse(d,*P(-45.6,-5.7,1.84),sct*cb)
 for i,(p0,knee,end,txt) in enumerate([
  ((-71,-65,6.32),(505,328),(157,328),'Footpath to the shore track'),
  ((-45.6,-56,5.20),(1266,282),(881,282),'Pack lane    /    4 m clear'),
  ((*T('W3',-69.5,-37.10),7.84),(603,546),(247,546),'W3   Projecting loft'),
  ((-31,-42.35,6.55),(1884,403),(2234,403),'Sheltered silk court'),
  ((-26,-20,5.40),(2046,629),(2267,629),'Retained grove'),
  ((*T('T1',-101,-16),3.90),(289,933),(127,933),'Dry hides'),
  ((-80.7,-11.60,3.75),(755,1299),(298,1299),'B1   Hull shed and slipway'),
  ((-61.5,-24,2.68),(1157,1375),(827,1375),'Market stair    /    24 rises'),
  ((-55.20,-13.30,4.44),(1574,1318),(2001,1318),'M1   Ochre loading canopy'),
  ((-45.6,-5.70,1.84),(1789,1155),(2241,1155),'Carrier court    /    Ø 11 m'),
  ((-61.5,14.9,1.32),(1554,1425),(1947,1425),'Level berth    /    +1.32')]):
  d.call(P(*p0),knee,end,txt,22,teal if i in [0,1,4,9]else ink)
 d.tx(104,1516,'G O L D E N    H O R N',25,teal,F=serif)
 d.tx(2294,1517,'Projection 23°   /   elevation 34°   /   use sheet 02 for set-out',20,ink,'end',halo=5,bg=water)
 d.end();d.rect(63,212,2272,1354,clear,rule,1.2)
 d.save('06-Oblique')
if __name__=='__main__':six()
