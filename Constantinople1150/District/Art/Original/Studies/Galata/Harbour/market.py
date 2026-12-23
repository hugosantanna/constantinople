from plans import *
def floor(d,M,q,b,up=False):
 t=.28 if up else .45
 x0,y0=M(*b['centre_xy']);w=b['width']*q;h=b['depth']*q
 d.rect(x0-w/2+6,y0-h/2+7,w,h,dark,op=.12)
 d.rect(x0-w/2,y0-h/2,w,h,ink,ink,1.5)
 d.rect(x0-w/2+t*q,y0-h/2+t*q,w-2*t*q,h-2*t*q,white,ink,1.25)
 if up:
  for u in np.arange(x0-w/2+t*q+7,x0+w/2-t*q-1,9):d.line(u,y0-h/2+t*q,u,y0+h/2-t*q,rule,.8)
 for o in openings:
  if b['kit']!=o['kit']or up!=(o['sill']>=3):continue
  fx=o['face'];u=o['offset']*q;length=o['clear_width']*q;k=t*q
  if fx in ('+Y','-Y'):
   a=x0+u-length/2;c=y0+(h/2-k if fx=='+Y'else -h/2)
   d.rect(a,c-.5,length,k+1,white,ink,1.3)
   if o['sill']>0:
    for y in [c+k*.35,c+k*.65]:d.line(a,y,a+length,y,teal,1.9)
   elif o['kind']=='door':
    hinge=a+length if b['id']=='M1'else a;sgn=-1 if b['id']=='M1'else 1
    d.line(hinge,c,hinge,c-length,wood,3.7);d.lines([(hinge+sgn*length*cos(h0),c-length*sin(h0))for h0 in np.linspace(0,pi/2,19)],ash,1.2,'5 4')
   else:d.line(a,c+k/2,a+length,c+k/2,clay,1.5,'6 5')
  else:
   a=x0+(w/2-k if fx=='+X'else -w/2);c=y0+u-length/2
   d.rect(a-.5,c,k+1,length,white,ink,1.3)
   if o['sill']>0:
    for x in [a+k*.35,a+k*.65]:d.line(x,c,x,c+length,teal,1.8)
   else:
    for hand in [0,1]:
     pivot=c+length*hand
     d.line(a+k,pivot,a+k+.5*length,pivot,wood,3.5)
     d.lines([(a+k+.5*length*sin(h0),pivot+(1-2*hand)*.5*length*cos(h0))for h0 in np.linspace(0,pi/2,19)],ash,1.2,'5 4')
 if b['kit']=='H':
  st=stairs['H'];x1=x0+q*st['endX'];x2=x0+q*st['startX'];y1=y0+q*(st['axisY']-st['width']*.5)
  if up:
   a,c,h,j=st['void']
   d.rect(x0+q*a,y0+q*c,q*(h-a),q*(j-c),wash,clay,1.65)
  d.rect(x1,y1,x2-x1,st['width']*q,stone,wood,1.5)
  for i in range(st['n']):d.line(x2-i*.285*q,y1,x2-i*.285*q,y1+1.10*q,wood,1.45)
  d.arrow(x2-5,y1+.55*q,x1+7,y1+.55*q,teal,2.7,12)
  if up:d.line(x0-2.6*q,y0-1.82*q,x0+1.91*q,y0-1.82*q,clay,4.5)
  d.tx(x0,y1+q*1.69,'18R  ·  17G',17,teal,'middle',b=1,halo=5)
def three():
 d=Sheet('03','The threshold at the market stair','W1 and M1 share a level apron. Keep the loaded animal on the east side of the porch and the central five metres open.','Ground & loft plans')
 M=mapfn(74,242,40,-77,-29.2);q=40;ext=(63,211,1677,1352)
 d.clip(*ext)
 d.rect(*ext,wash)
 polys(d,M,landing,'#eee3c8',wood,1.5)
 polys(d,M,access,'#e6c683',wood,1.5)
 polys(d,M,turn,'#edd29b',teal,2,'10 6')
 d.lines([M(x,y)for x,y in turnxy],teal,2.4,'11 5')
 for i in [133,233,377]:
  d.arrow(*M(*turnxy[i]),*M(*turnxy[i+8]),teal,3.0,13)
 for g in [turnenv.exterior,*turnenv.interiors]:
  d.lines([M(x,y)for x,y in g.coords],wood,1.2,'5 5',.84)
 d.arrow(*M(-45.6,-24),*M(-45.6,-19),teal,2.7,15)
 for i,k,tp,r in trees:
  if -45<tp.x<-30 and -28<tp.y<1:tree2(d,*M(tp.x,tp.y),r*.78*q,i+19)
 for k in ('M2 yard','W2 yard','D','Hitch strip'):polys(d,M,patches[k][0],'#f9eed4',ash,1.2)
 polys(d,M,walk,'#fbf0d5',ash,1.6)
 polys(d,M,cheeks,'#cdb489',wood,.98)
 for st in street[:2]:
  for i in range(6):
   y=st['first_y']-i*.38
   d.line(*M(-64,y),*M(-59,y),ink,2.1)
   if i<5:d.line(*M(-64,y-.08),*M(-59,y-.08),wood,1.1)
 d.arrow(*M(-61.5,-17.9),*M(-61.5,-21.7),clay,3,16)
 for tag in ['W1','M1']:
  b=by[tag]
  x,y=M(*anchors[tag][:2]);u,v=M(*b['centre_xy'])
  d.group('floors-'+tag,f'rotate({anchors[tag][2]} {x} {y}) translate({x-u} {y-v})')
  floor(d,M,q,b)
  polys(d,M,b['roof_plan'],clear,ash,1.7,'7 6')
  if tag=='W1':
   d.hdim(*[M(a,0)[0]for a in(-73.2,-65.2)],M(0,-24.49)[1],'8.00',M(0,-23.6)[1])
   d.vdim(M(-74.2,0)[0],M(0,-23.6)[1],M(0,-17)[1],'6.60',M(-73.2,0)[0])
  d.end()
 for val,info in [(shade,canopy),(porch,canopy['porch']),(hood,dict(posts=post_centres['W1']))]:
  polys(d,M,val,och if val==shade else stone,wood,2,'10 4',.80)
  if val!=shade:polys(d,M,val,'url(#timber)',clear)
  for a,b in info['posts']:d.circ(*M(a,b),4.7,dark,white,1.3)
 for u,v in canopy['wall_pins']:d.line(*M(u,v),*M(u,-13.22),wood,1.7)

 # Dimension chain (all values to exterior finish).
 for a,b,txt in [(-64,-59,'5.00'),(-57.8,-49,'8.80'),(-47.6,-43.6,'4.00')]:
  d.hdim(M(a,0)[0],M(b,0)[0],M(0,-27.70)[1],txt,M(0,-24.32)[1],sz=21)
 d.hdim(*[M(a,0)[0]for a in(-57.7,-52.1)],M(0,-9.63)[1],'5.60',M(0,-13)[1],sz=21)

 d.vdim(M(-48.18,0)[0],M(0,-24.2)[1],M(0,-17)[1],'7.20',M(-49,0)[0])
 d.vdim(M(-58.31,0)[0],M(0,-17)[1],M(0,-13)[1],'4.00',M(-57.70,0)[0],sz=18)
 d.label(*M(-61.5,-25.8),'L1   +2.68',21,teal)
 d.label(*M(-61.5,-22.6),'F1   6 risers',19,clay)
 d.label(*M(-61.5,-16.15),'+1.84',20,teal)
 d.label(*M(-69.56,-20.42),'W1  ·  Cooper   +11°',21,dark)
 d.tx(*M(-69.56,-19.52),'clear 7.10 × 5.70',19,ash,'middle')
 d.label(*M(-53.4,-20.6),'M1  ·  Factor',21,dark)
 d.tx(*M(-53.4,-19.8),'clear 7.90 × 6.30',19,ash,'middle',halo=5)
 d.tx(*M(-70.16,-15.21),'bench hood',17,ink,'middle',b=1,halo=4,angle=11)
 d.tx(*M(-55.71,-14.94),'Linen',17,ink,'middle',b=1)
 d.label(*M(-50.35,-15.9),'Porch',17,wood)
 d.tx(*M(-45.6,-15.75),'PACK LANE',20,teal,'middle',b=1,space=1.8)
 d.tx(*M(-45.6,-14.84),'4 m overhead',17,ink,'middle')
 # Working cargo is confined to the two removable strips.
 for key in ['repair','hoops','loading']:
  polys(d,M,staging[key],'#d3b98b',wood,1.5,'6 4')
 for a in [-71.58,-70.68,-69.78,-68.88,-67.98]:d.rect(*M(a,-12.65),.69*q,.63*q,stone,wood,1.7)
 for i in range(10):
  a=-54.11+.79*(i%2);b=-14.51+.76*(i//2)
  d.circ(*M(a,b),.244*q,tile,wood,1.3);d.circ(*M(a,b),.111*q,rus,cream,.9)
 for o in doors:
  if o['tag'] not in ('M1','W1'):continue
  polys(d,M,o['landing'],clear,teal,1.65,'5 4')
  d.circ(*M(*aim(o)),4.8,teal,cream,1.4)
 boatshape(d,M,q,'SkiffRepair')
 d.label(*M(-72.23,-2.90),'Repair skiff',18,ink)
 d.tx(*M(-61.50,-6.6),'Q U A Y     +1.84',23,teal,'middle',b=1)
 d.arrow(*M(-61.5,-5.85),*M(-61.5,-1.42),teal,2.8,15)
 d.tx(*M(-61.5,-.10),'To berth',20,ink,'middle',b=1)
 d.tx(*M(-45.6,-5.96),'Ø 11.00',30,ink,'middle',b=1)
 d.tx(*M(-45.6,-5.02),'Clear turn',22,teal,'middle',b=1)
 d.tx(*M(-45.6,-4.21),'X −45.60    Y −5.70',17,ink,'middle')
 d.hdim(*[M(a,0)[0]for a in (-51.1,-40.1)],M(0,.75)[1],'11.00',M(0,-5.70)[1])
 d.north(1670,329)
 d.label(*M(-55,-6.5),'●   Door approach',18,teal)
 d.call(M(-52.22,-17.1),M(-50.8,-11.4),M(-48.9,-11.4),'3.68 clear',17)
 d.call(M(*T('W1',-64.78,-24.02)),M(-64.36,-10.40),M(-69.7,-10.40),'0.51 eave setback',18)
 d.line(*M(-53.4,-25.05),*M(-53.4,-10.32),teal,1.2,'9 6 3 6',.40)
 for y in [-25.1,-10.32]:d.label(*M(-53.4,y),'B',16,teal)
 d.scale(170,1517,q,5,5);d.label(549,1520,'1 : 100   •   finish faces',19,ink)
 d.end();d.rect(*ext,clear,rule,1.2)
 x=1784
 d.small(x,252,'M1     /     Loft at +5.14')
 M2=mapfn(2039,472,40,-53.4,-20.6)
 floor(d,M2,q,by['M1'],True)
 d.tx(2038,497,'Upper room',23,dark,'middle',b=1,halo=5)
 d.tx(2038,529,'8.24 × 6.64 clear',19,ash,'middle',halo=5)
 d.hdim(1863,2215,299,'8.80',328)
 d.vdim(2250,328,616,'7.20',2215)
 d.tx(2038,660,'Upper masonry 0.28   •   flush outer face',20,ash,'middle')
 d.line(x,694,2325,694,rule)
 d.subhead(x,754,'The rear stair')
 yy=d.paragraph(x,797,'Climb toward −X on a 1.10 m timber flight. Rise 3.30 in 18 equal risers with 17 goings of 0.285. The stairwell is 4.51 × 1.32. Guard its open long side and low end.',518,22,31)
 d.line(x,yy+7,2325,yy+7,rule)
 d.subhead(x,yy+66,'A free passage')
 yy=d.paragraph(x,yy+109,'The new angle leaves 0.51 m from the W1 eave to the stair. Keep 5 m between the cheeks. Approach the M1 porter’s bay 0.85 m right of centre to pass the porch post.',518,22,31)
 d.line(x,yy+7,2325,yy+7,rule)
 d.subhead(x,yy+66,'Turn at the porch')
 yy=d.paragraph(x,yy+109,'Test envelope 2.60 × 1.50 m including panniers. The dashed turn clears its boundary by 0.81 m across 541 poses. Keep rope and jars off the apron.',518,22,31)
 d.tx(x,1541,'B–B   •   Centre cut on sheet 04',20,clay,b=1)
 d.save('03-Market')
if __name__=='__main__':three()
