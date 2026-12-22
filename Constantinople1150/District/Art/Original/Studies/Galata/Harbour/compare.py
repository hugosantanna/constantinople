"""Matched settlement plates. The comparison uses the retained issue 1 dimensions directly."""
from plans import *
def plate(d,x,now):
 y=297;q=4000/384;ext=(x,y,1100,913);M=mapfn(x,y,q,-113,-69)
 d.clip(*ext)
 d.rect(*ext,'#eeecd8')
 # Match both sets against exactly the same field of view and terrain.
 xs=np.arange(-115,-5,1.);ys=np.arange(-72,21,1.);xx,yy=np.meshgrid(xs,ys);u,v=bank(xx,yy)
 zz=G(np.stack([v,u],axis=-1));cs=contourpy.contour_generator(x=xs,y=ys,z=zz,fill_type='OuterOffset')
 for ps in cs.filled(-100,0)[0]:
  d.poly([M(*p)for p in ps],water,clear);d.poly([M(*p)for p in ps],'url(#water)',clear)
 for z in range(-2,9):
  for ps in cs.lines(z):d.lines([M(*p)for p in ps],sea if z<=0 else '#c4b999',1.15 if z==0 else .97,'6 5'if z<0 else '')
 d.lines([M(*p)for p in oldlane.coords],stone,3*q)
 d.lines([M(*p)for p in oldlane.coords],wood,1,'8 5')
 for i,k,p,r in trees:
  if -116<p.x<-6 and -77<p.y<13:tree2(d,*M(p.x,p.y),q*r*.76,i*23)
 aprons0=[box(b['left'],b['front'],b['right'],-17.50-10*(int(k[1])-1))for k,b in by.items()if k[0]in'MW'and k[1]!='1']
 aprons0.extend([box(-58.02,-43.67,-55.92,-37.5),box(-59,-18.8,-57.8,-17)])
 floors=[p for p,_,_ in patches.values()]if now else [dry,silk,drywalk,quay,westpath,westapron,*westcourts,*crossplan,*aprons0]
 for p0 in [*floors,shorewalk,trail]:polys(d,M,p0,'#dac29d','#927554',.83)
 polys(d,M,walk,'#fae6bf',wood,1.3)
 polys(d,M,slip,stone,wood)
 for x0 in [-81.8,-79.6]:d.line(*M(x0,-11.6),*M(x0,7.8),wood,2.5)
 polys(d,M,jetty,wood,ink,1.3)
 for y0 in np.arange(4.22,15.15,.34):d.line(*M(-63.1,y0),*M(-59.90,y0),stone,.7)
 for name in ('Skiff','SkiffRepair','Coaster'):boatshape(d,M,q,name)
 polys(d,M,road,honey,wood,1.4);polys(d,M,turn,honey,wood,1.4)
 d.lines([M(*p0)for p0 in xyfull[::4]],teal,1.7,'7 5')
 d.circ(*M(-45.60,-5.70),2.8,teal,clear)
 for st in street:
  for i in range(6):
   v0=st['first_y']-.38*i;d.line(*M(-64,v0),*M(-59,v0),rus,1.6)
 d.lines([M(*p0)for p0 in quayfront],ink,2.3)
 for tag,ex in extras.items():polys(d,M,E[tag]if now else box(*ex['bounds']),wood,rus,1.3)
 for rect0 in (shade,porch,hood if now else shophood):polys(d,M,rect0,och if rect0==shade else wood,rus,1.3)
 if now:
  for n,g,t in pockets.values():polys(d,M,g,wood,ink,1)
 for k in ('silk','hide'):
  for a,c in (racks2 if now else racks)[k]:d.line(*M(*a),*M(*c),clay if k=='silk'else wood,4)
 for k,b in by.items():
  mass(d,M,b,True,now,False)
  u,v=M(*(anchors[k][:2]if now else b['centre_xy']))
  if k in ['B1','M1']:d.tag(u,v,k,teal,16)
  elif now:d.tx(u,v+6,lab(f'{anchors[k][2]:+d}°'),18,dark,'middle',b=1,halo=5,bg=cream)
  else:d.tx(u,v+6,k,18,dark,'middle',b=1,halo=5,bg=cream)
 d.north(x+1038,y+112)
 d.scale(x+77,y+858,q,20,4)
 d.tx(x+1043,y+874,'G O L D E N   H O R N',20,teal,'end',F=serif)
 d.end();d.rect(*ext,clear,rule,1.4)
def nine():
 d=Sheet('09','How the streets grew around the stair','Identical extent and scale. Both retain the 5 m market stair, the four landings, the quay line and the route to the ridge.','Before and after')
 for x,t,s,now in [(64,'01     /     First scheme','One frontage line',False),(1235,'02     /     Revised plots','Twelve turns and two fixed faces',True)]:
  d.small(x,249,t);d.tx(x+1090,250,s,23,ash,'end',b=1)
  plate(d,x,now)
 d.small(65,1259,'Both plans    /    1 : 384')
 d.tx(2334,1259,'Teal labels hold the first anchors. Angles turn clockwise from the original quay grid.',21,ash,'end')
 for x,head,desc in [(65,'Toward the slip','The cooper turns 11° to the repair boats. The hull frame and factor keep the old quay line. The spar store turns back to meet the cut-through from the dry hides.'),(845,'Along the drain','The chandler and loft face into the stair. Their far corners follow the kink in the runoff lane. The upper house turns toward the gate, leaving a deep apron under its porch.'),(1627,'Around a clean court','Across the carrier road, the silk workroom follows the upper shoulder. The gallery angles back to shelter the racks. The two short runs leave a broad way through to the posts.')]:
  d.line(x,1297,x+700,1297,rule);d.subhead(x,1355,head,33);d.paragraph(x,1400,desc,690,23,33,ink)
 d.save('09-Comparison')
if __name__=='__main__':nine()
