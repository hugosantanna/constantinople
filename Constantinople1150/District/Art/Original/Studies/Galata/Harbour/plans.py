"""Site and quarter sheets from the same two-dimensional set-out."""
from pen import *
from audit import *
import contourpy
def polys(D,M,g,fill,stroke=ink,w=1,dash='',op=1):
 for pp in outlines(g):D.poly([M(*t0)for t0 in pp],fill,stroke,w,dash,op)
def coast(d,M,ext,q,wide):
 x,y,w,h=ext
 d.rect(x,y,w,h,'#f2eddc')
 # Project the sampled bank grid once for an honest zero contour.
 a,b=M(0,0)
 xx=np.arange((x-a)/q-1,(x+w-a)/q+2,1)
 yy=np.arange((y-b)/q-1,(y+h-b)/q+2,1)
 X,Y=np.meshgrid(xx,yy);u0,v0=bank(X,Y);zz=G(np.stack((np.clip(v0,V[0],V[-1]),np.clip(u0,U[0],U[-1])),axis=-1))
 cs=contourpy.contour_generator(x=xx,y=yy,z=zz,fill_type='OuterOffset')
 outer,_=cs.filled(-100,0.)
 for zone in outer:
  pts0=[M(*p0)for p0 in zone]
  d.poly(pts0,water,clear);d.poly(pts0,'url(#water)',clear)
 for k in np.arange(-5,23,1 if wide else .5):
  for line in cs.lines(k):
   if len(line)<2:continue
   d.lines([M(*p0)for p0 in line],sea if k<=0 else '#a1946d',2.0 if k==0 else .95,'5 6'if k<0 else '',1 if k==0 else .58)
 d.lines([M(*pt0) for pt0 in oldlane.coords],stone,3.8*q,op=.55)
 d.lines([M(*pt0) for pt0 in oldlane.coords],wood,1.4,'8 8',.68)
 # Existing, unchanged low work.
 for i,k,geom in standins:
  polys(d,M,geom,'#d0c4ac','#968771',1.1)
  d.lines([M(*t)for t in list(geom.exterior.coords)[::2][:2]],grey,1)
 blocked={i[0] for i in actions}
 for n0 in ('SykaiStones','SykaiGardens','SykaiPlots','SykaiStages'):
  for ident,poly0,z0 in mesh[n0]:
   if ident in blocked or poly0.is_empty:continue
   if not (x-140<M(*poly0.centroid.coords[0])[0]<x+w+140 and y-140<M(*poly0.centroid.coords[0])[1]<y+h+140):continue
   polys(d,M,poly0,'#867a67'if n0=='SykaiStages'else'#b9b198','#938c7b',.8 if wide else 1)
 for i,k,tp,r in bushes:
  if not any(row[0].startswith('PortPreserve.csv:'+str(i)+' ')for row in actions):
   tx,ty=M(tp.x,tp.y)
   if x-40<tx<x+w+40 and y-40<ty<y+h+40:d.circ(tx,ty,.44*q*r,'#b7bf93',leaf,.55,op=.8)
 for i,k,tp,r in trees:
  tx,ty=M(tp.x,tp.y)
  if x-70<tx<x+w+70 and y-70<ty<y+h+70:tree2(d,tx,ty,r*.76*q,23*i)
def boatshape(d,M,q,tag):
 x,y,z,a,w,h=boats[tag];mx,my=M(x,y)
 d.group(tag,f'rotate({a} {mx} {my})')
 w*=q*.5;h*=q*.5
 for i,f0 in enumerate((wood,'#734d3a','#cd9863')):
  ww=w*(1-i*.15);hh=h*(1-i*.09)
  ps=[(mx+ww*sqrt(max(0,1-abs(t)**2.15)),my+t*hh)for t in np.linspace(-1,1,26)]
  ps.extend([(2*mx-u,v)for u,v in ps[::-1]]);d.poly(ps,f0,ink if i==0 else wood,1.5 if i==0 else 1)
 for t in [-.45,0,.45]:
  d.line(mx-w*.8,my+t*h,mx+w*.8,my+t*h,ink,2.6);d.line(mx-w*.8,my+t*h,mx+w*.8,my+t*h,honey,1.3)
 if tag=='Coaster':d.line(mx-w*.2,my-h*.6,mx+w*.24,my+h*.9,cream,2.6)
 d.end()
def mass(d,M,b,wide=False,current=True,number=True):
 tag=b["id"];a0,b0=M(*b["centre_xy"]);a1,b1=M(*anchors[tag][:2]);yaw=anchors[tag][2]
 d.group("roof-"+tag,f"rotate({yaw} {a1} {b1}) translate({a1-a0} {b1-b0})" if current else "")
 a,c,h,f=b['roof_plan'].bounds
 xa,ya=M(a,c);xb,yb=M(h,f)
 d.rect(xa+4,ya+6,xb-xa,yb-ya,ink,op=.13)
 g=b['kit']
 fill={'W':'#dfa586','R':'#c88364','S':'#d8a26c','B':'#d29462','H':tile}[g]
 d.rect(xa,ya,xb-xa,yb-ya,fill,ink,1.25 if wide else 2.0)
 yc=(ya+yb)*.5;xc=(xa+xb)*.5
 if b['form']=='long gable':
  d.rect(xa,ya,xc-xa,yb-ya,cream,op=.23);d.line(xc,ya,xc,yb,rus,1.7)
 else:
  h=(yb-ya)*.5 if b['form']=='hip'else 0
  d.poly([(xa,ya),(xb,ya),(xb-h,yc),(xa+h,yc)],cream,clear,op=.23)
  if h:
   d.poly([(xa,ya),(xa+h,yc),(xa,yb)],ink,clear,op=.14)
   d.poly([(xb,ya),(xb-h,yc),(xb,yb)],cream,clear,op=.33)
   for xx,dd in [(xa,h),(xb,-h)]:
    d.lines([(xx,ya),(xx+dd,yc),(xx,yb)],rus,1.4)
  d.line(xa+h,yc,xb-h,yc,rus,2)
 if not wide:
  a1,c1,h1,f1=b['wall_plan'].bounds
  xa1,ya1=M(a1,c1);xb1,yb1=M(h1,f1)
  d.rect(xa1,ya1,xb1-xa1,yb1-ya1,clear,ink,1.2,'5 4')
  if g not in 'BS':
   for o in openings:
    if o['kit']==g and o['face']=='+Y'and o['sill']==0:
     x1,y1=M(b['centre_xy'][0]+o['offset'],b['front'])
     d.poly([(x1,y1+2),(x1-6,y1+12),(x1+6,y1+12)],dark,cream,1)
  elif g=='B':
   for p0 in posts[b['id']]:
    d.circ(*M(*p0),3.5,ink,cream,1)
 d.end()
 if number and not wide:d.tag(*(M(*anchors[tag][:2])if current else (xc,yc)),tag,dark if tag not in ('M1','B1')else teal,20)
def plot(d,M,q,wide):
 for p0,f,n in patches.values():polys(d,M,p0,'#e3d6b9',ash,1.1)
 for p0 in [trail,shorewalk]:polys(d,M,p0,'#e3d6b9',ash,1.1)
 polys(d,M,landing,'#e9d7b6',wood,1.7)
 if not wide:
  for _,g,_ in pockets.values():polys(d,M,g,wood,ink,1.35)
  d.lines([M(x-.94,y)for x,y,h in joints],sea,1.8)
 d.lines([M(*p0)for p0 in quayfront],ink,3)
 polys(d,M,slip,'#d7c4a0',ash,1.2)
 for x0 in slipway['rail_centres_x']:d.line(*M(x0,-11.6),*M(x0,7.8),wood,2.4)
 polys(d,M,jetty,'#b48756',ink,1.45)
 if not wide:
  for y in np.arange(4.25,15.2,.29):d.line(*M(-63.10,y),*M(-59.90,y),rus,.8)
  for p0 in pier['posts']:d.circ(*M(*p0),2.2,ink,cream,.8)
  for name,rg in racks2.items():
   if not isinstance(rg,list):continue
   for j,(p1,p2)in enumerate(rg):
    d.line(*M(*p1),*M(*p2),wood,3)
    for p0 in [p1,p2]:d.circ(*M(*p0),3.4,ink,cream,1)
    pa=np.array(p1);pb=np.array(p2)
    for k in range(4):
     u,v=M(*(pa+(pb-pa)*(.16+k*.226)))
     angle=degrees(atan2(*(pb-pa)[::-1]))
     d.group('cloth',f'rotate({angle} {u} {v})');d.rect(u-q*.42,v-5,.84*q,10,[gold,rus,clay,tint][k]if name=='silk'else stone,wood,.8);d.end()
 polys(d,M,walk,'#f6e8ce',wood,1.35)
 if not wide:polys(d,M,cheeks,'#9b896e',wood,.64)
 for st in street:
  for i in range(6):
   y=st['first_y']-i*.38
   d.line(*M(-64,y),*M(-59,y),rus,1.95 if not wide else .88)
 polys(d,M,road,'#e9c887','#9b6d34',1.8)
 polys(d,M,turn,'#edd299','#886834',1.3,'6 6')
 d.lines([M(*p0)for p0 in xyfull[::6]],teal,2.05,'11 6')
 for t in [18,57,88,118,140]:
  p0,p1=xy_at(np.array([t,t+3]));d.arrow(*M(*p0),*M(*p1),teal,2.3,13 if wide else 16)
 for st in [shade,porch,hood]:
  polys(d,M,st,och if st==shade else wood,rus,1.6)
  if not wide and st==shade:
   for x in np.arange(-57.2,-52.1,.68):d.line(*M(x,-17),*M(x,-13),cream,1.5)
 for tag,ex in extras.items():
  base=E[tag]
  polys(d,M,base,'#d9985a',rus,1.7)
  if not wide:polys(d,M,base,'url(#tile)',clear)
 for k in ('Skiff','Coaster','SkiffRepair'):boatshape(d,M,q,k)
 for b in buildings:mass(d,M,b,wide)
def existing(d,M):
 F=lambda x,y:M(*fortpt(x,y))
 polys(d,M,fort,'#ddd0b6',ink,3.2);polys(d,M,fort.buffer(-2.35),'#eee5d1',grey,1.3)
 for x,y,w,h in [(-9.55,17.31,12.428,14.96),(14.74,-19.61,9.93,10.27),(12.31,1.68,7.51,24.18),(-9.19,-16.45,15.77,9.87)]:
  d.poly([F(*p0)for p0 in quad(x-w*.5,y-h*.5,x+w*.5,y+h*.5)],'#a49278',ink,1.7)
  d.line(*F(x-w*.5,y-h*.5),*F(x+w*.5,y+h*.5),ink,1.1)
  d.line(*F(x+w*.5,y-h*.5),*F(x-w*.5,y+h*.5),ink,1.1)
 for z0 in [fortstep,mooring]:polys(d,M,z0,wood,ink,1.6)
 for y0 in np.arange(-32.9,-25,.72):d.line(*F(-2.1,y0),*F(2.1,y0),cream,1)
 d.lines([M(*p0)for p0 in chain.coords],ink,2.85,'7 6')
 for p0 in stages:polys(d,M,p0,clear,teal,1.6,'5 5')
 for p0 in [*stages,gates]:
  polys(d,M,p0.buffer(4),clear,teal,1.3,'9 8')
def one():
 d=Sheet('01','The approach from the ridge','A four-metre lane leaves the ridge road, bends through the trees and reaches the turning court beside the stair.','Site & access')
 q=4000/720;ext=(66,213,1728,1350);M=mapfn(66,213,q,-131,-184)
 d.clip(*ext);coast(d,M,ext,q,True)
 d.lines([M(*loc(u,v))for u,v in ridge[-18:,1:3]],teal,4)
 existing(d,M);plot(d,M,q,True)
 d.circ(*M(*rxy[0]),7,white,teal,3.6)
 d.circ(*M(-45.6,-5.70),5.4,teal,white,1.5)
 for i,txt in [(0,'A'),(51,'B'),(110,'C')]:
  x,y=M(*xy_at([i])[0]);d.circ(x,y,14,teal,cream,1.7);d.tx(x,y+6,txt,17,white,'middle',b=1)
 d.call(M(*rxy[0]),M(16,-171),M(62,-171),'Ridge road   +9.395',22)
 d.call(M(-26,-94),M(-9,-85),M(29,-85),'Pack lane   4.00',22)
 d.call(M(-83,-36),M(-104,-51),M(-127,-51),'Hull yard',21)
 d.call(M(-38,-47),M(-19,-62),M(6,-62),'Silk court',21)
 d.call(M(-61.5,13.0),M(-78,28),M(-123,28),'Working landing',22)
 d.call(M(-45.6,-5.7),M(-32,14),M(-9,14),'Turn   +1.84',20)
 d.call(M(*stages[0].centroid.coords[0]),M(9,22),M(36,22),'West stage',20)
 d.call(M(*stages[1].centroid.coords[0]),M(137,-30),M(109,-30),'East stage',20)
 d.call(M(*fortpt(0,-32)),M(53,-40),M(26,-40),'Rear gate',20)
 d.call(M(*fortpt(-9.55,31)),M(121,31),M(154,31),'Chain gear',21)
 d.label(*M(*fortpt(0,-1)),'Kastellion',21,ink)
 d.tx(*M(38,45),'G O L D E N   H O R N',28,blue,'middle',F=serif)
 d.tx(*M(107,53),'To the opposite bank',19,blue,b=1,halo=4)
 d.label(*M(-95,-135),'Retained houses',20,ash);d.label(*M(63,-62),'Existing shore path',18,wood)
 d.label(*M(61,-126),'Retained woodland',20,moss)
 d.north(1717,330)
 d.scale(151,1521,q,40)
 d.label(574,1527,'1 : 720   •   existing contours every metre',19,ink)
 d.end();d.rect(*ext,clear,rule,1.5)
 x=1833;w=490
 d.small(x,253,'01    /    Control')
 d.subhead(x,302,'The west stage grid')
 y=d.paragraph(x,345,'The existing west jetty pivot defines X 0, Y 0. Its bank coordinates are U −72, V −42. Rotate the bank axes +28° clockwise. X runs along shore. Y points out to sea.',w,22,32)
 d.line(x,y+6,2327,y+6,rule)
 d.small(x,y+53,'02    /    Road levels')
 for i,(ct,title,desc) in enumerate([('A','Ridge join','U −5.00   V −170.00   Z +9.3954'),('B','Wooded bend','18.50 m minimum path radius'),('C','Lower aisle','9.64% maximum downhill grade')]):
  yy=y+109+i*86;d.circ(x+18,yy-7,16,teal,clear);d.tx(x+18,yy,ct,20,white,'middle',b=1)
  d.tx(x+52,yy,title,23,ink,b=1);d.tx(x+52,yy+31,desc,21,ash)
 y+=371;d.line(x,y,2327,y,rule)
 d.small(x,y+48,'03    /    Keep clear')
 yy=y+89
 for k,val in [('West fishing stage','6.10'),('Kastellion and gear','60.34'),('Chain centreline','115.18'),('East fishing stage','152.31')]:
  d.tx(x,yy,k,22,ink);d.tx(2324,yy,val+' m',23,teal,'end',b=1);yy+=41
 yy=d.paragraph(x,yy+4,'Distances start at the proposed work limit, including its grading margin. Dashed teal lines show a 4 m reference buffer.',w,21,29)
 d.line(x,yy+3,2327,yy+3,rule);d.small(x,yy+50,'04    /    Basis')
 yy=d.paragraph(x,yy+94,'The fort site and surviving wall fabric are documented. The upper works follow the game. The streets and yards are proposals.',w,21,30)
 d.small(x,1542,'A–B    site       /       D–E    layout',clay,17)
 d.save('01-Approach')
def two():
 d=Sheet('02','The bends in the market streets','Twelve plots turn toward the stair, the drain and the older tracks. The hull frame and factor’s house hold the quay line.','Settlement plan')
 q=16;M=mapfn(90,245,q,-111,-64)
 ext=(66,213,1737,1348);d.clip(*ext);coast(d,M,ext,q,False);plot(d,M,q,False)
 # Coordinate ticks. Use the quay grid throughout.
 for x in range(-110,-9,10):
  xx=M(x,-64)[0];d.line(xx,214,xx,228,ink,1.35);d.tx(xx,254,lab(x),18,ink,'middle',b=1,halo=4)
 for y in range(-60,20,10):
  yy=M(-110,y)[1];d.line(67,yy,80,yy,ink,1.5);d.tx(86,yy+6,lab(y),17,ink,b=1,halo=4)
 d.tx(1790,251,'X',20,ink,'end',b=1,halo=5);d.tx(84,1540,'Y',20,ink,b=1,halo=5)
 for c in crosses:d.tx(*M(-61.50,c['y']+.40),znum(c['z']),18,ink,'middle',b=1,halo=4)
 d.tx(*M(-45.03,-37),'PACK LANE  ·  4.00',18,teal,'middle',b=1,space=1.6,angle=-90,halo=4)
 d.arrow(*M(-61.5,-22),*M(-61.5,-24.5),clay,2,14)
 d.call(M(-64,-60.5),M(-79,-60.2),M(-95,-60.2),'To shore path   3.00',18)
 d.hdim(*[M(a,-58)[0]for a in [-64,-59]],M(0,-57.95)[1],'5.00',sz=16)
 d.vdim(M(-94,-11)[0],M(0,-26)[1],M(0,-11.60)[1],'14.40',M(-84.5,0)[0],sz=19)
 d.hdim(*[M(a,-1)[0]for a in [-84.5,-76.9]],M(0,-6)[1],'7.60',M(0,-11.6)[1],sz=19)
 d.label(*M(-45.6,-5.45),'Ø11.00',21,teal)
 d.tx(*M(-45.6,-3.6),'TURN',16,ink,'middle',b=1,space=2)
 d.label(*M(-61.5,-5.6),'+1.84',20,teal)
 d.label(*M(-61.5,-10.4),'Market stair',20,clay)
 d.label(*M(-31.0,-61.0),'Silk court   +4.36',19,teal)
 d.label(*M(-101.8,-31.2),'Dry hides',19,wood)
 d.label(*M(-27,-17),'Grove retained',19,moss)
 d.label(*M(-26,-3.3),'Foot spur',19,teal)
 d.call(M(-54.6,-14.7),M(-53.4,-11.1),M(-49,-11.1),'Ochre linen',17)
 d.call(M(-80.7,5),M(-90,9),M(-100,9),'Hull slip',20)
 d.call(M(-60.3,14.7),M(-55,16.5),M(-43,16.5),'New berth   +1.32',21)
 d.tx(*M(-25,12),'G O L D E N    H O R N',21,blue,'middle',F=serif)
 d.tx(*M(-61.5,17.5),'A',20,ink,'middle',b=1,halo=4)
 d.tx(*M(-61.5,-61.2),'A',20,ink,'middle',b=1,halo=4)
 d.north(1735,365);d.scale(167,1511,q,20);d.label(660,1518,'1 : 250',19,ink)
 d.end();d.rect(*ext,clear,rule,1.2)
 x=1839
 d.small(x,254,'Building key');d.tx(2192,254,'YAW',18,ash,'end',b=1);d.tx(2324,254,'FLOOR Z',18,ash,'end',b=1)
 yy=312
 for b in buildings:
  d.tag(x+22,yy-7,b['id'],ink,18);d.tx(x+63,yy,b['use'],21,ink);d.tx(2192,yy,lab(f"{anchors[b['id']][2]:+d}°"),21,clay,'end',F=mono,b=1);d.tx(2324,yy,znum(b['ffl']),22,teal,'end',F=mono,b=1)
  yy+=46
  if b['id']in['M4','W4','B3','S2']:yy+=11;d.line(x,yy-32,2324,yy-32,rule)
 d.line(x,yy-12,2324,yy-12,rule);d.small(x,yy+38,'Reading the plan')
 for i,(txt,f)in enumerate([('Roof edge and wall inset',tint),('Pack lane and turn',honey),('Retained grove',lichen)]):
  y=yy+82+i*39;d.rect(x,y-17,34,20,f,ink,1)
  if i==0:d.rect(x+4,y-14,26,14,clear,ink,1,'4 3')
  d.tx(x+51,y,txt,21,ink)
 y+=42;d.poly([(x+16,y-20),(x+6,y-3),(x+26,y-3)],dark,cream,1);d.tx(x+51,y,'Ground entrance',21,ink)
 d.line(x,y+24,2324,y+24,rule)
 d.small(x,y+71,'Site joint   /   A–A')
 y=d.paragraph(x,y+112,'Look inland along X −61.50. The four upper streets cross the stair on level landings. Each reaches the pack lane at the same centre level.',486,21,29)
 d.tx(x,1541,'0.50 m contours   •   existing ground',20,ash)
 d.save('02-Quarter')
if __name__=='__main__':one();two()
