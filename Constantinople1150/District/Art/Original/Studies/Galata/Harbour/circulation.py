"""Public passage test. Visible blue area is a connected set of possible pedestrian centres."""
from plans import *
from swing import *
def holepoly(d,M,g,f,c=clear,w=.8,op=1):
 for part in shp.get_parts(g):
  if not isinstance(part,Polygon):continue
  path=''.join('M'+'L'.join('%.2f %.2f'%M(*t)for t in loop.coords)+'Z'for loop in [part.exterior,*part.interiors])
  d.add(f'<path d="{path}" {style(f,c,w,op=op)} fill-rule="evenodd"/>')
def eleven():
 d=Sheet('11','From every door to the water','The blue area traces the connected positions of a pedestrian’s centre after allowing 0.40 m on every side. It continues to the ridge.','Route and door checks')
 x0=65;y0=214;ext=(x0,y0,1640,1350);q=16;M=mapfn(x0,y0,q,-112,-66)
 d.clip(*ext);d.rect(*ext,'#efebdc')
 for g in [paving]:holepoly(d,M,g,'#f7eacd','#a09378',1.5)
 net=max(shp.get_parts(public.difference(low).buffer(-.40)),key=lambda g:g.area)
 holepoly(d,M,net,'#9ccfc7','#488985',1.04,.85)
 polys(d,M,cheeks,wood,wood,.8)
 for g in [walk,access]:polys(d,M,g,clear,teal,1.6,'6 6')
 for st in street:
  for i in range(6):
   y=st['first_y']-.38*i;d.line(*M(-64,y),*M(-59,y),teal,1.3)
 for tag,g in walls.items():
  if tag not in ('B1','S2'):polys(d,M,g,'#cfb69b',ink,1.9)
  else:polys(d,M,g,clear,ink,1.6,'4 5')
  polys(d,M,shells[tag],clear,ash,1,'5 4')
 for k,kind,face0,i,t,limit,s,h,g,dist0 in leafs:
  if s-by[k]['ffl']>=3:continue
  polys(d,M,g,och if kind=='shutter'else stone,rus,.9,op=.90)
 holepoly(d,M,rigids,'#876248','#673c2c',1)
 for o in doors:
  polys(d,M,o['landing'],white,ink,1.2)
  d.line(*M(*o['ends'][0]),*M(*o['ends'][1]),white,4)
  d.line(*M(*o['centre']),*M(*aim(o)),teal,2)
  d.circ(*M(*aim(o)),5.6,teal,white,1.3)
 for k in by:
  xy=anchors[k][:2]
  if k=='B1':xy=(-80.7,-12.72)
  d.tag(*M(*xy),k,ink,18)
 d.lines([M(*p)for p in turnxy],teal,2.6,'7 4')
 d.call(M(-48.25,-31.1),M(-40.5,-29.7),M(-28,-29.7),'Carrier rail  /  X −48.25',18)
 d.call(M(*fore('W3',2.30,1.4)),M(-77.5,-41.45),M(-102,-41.45),'Stave return',18)
 d.call(M(*fore('B3',-3.36,.78)),M(-95,-46.3),M(-108,-46.3),'Adze blocks',18)
 d.call(M(*fore('M4',1.75,1.34)),M(-52,-61.3),M(-38,-61.3),'Inn bench',18)
 d.call(M(-93.8,-24.04),M(-97,-34),M(-108,-34),'Hide path',18)
 d.call(M(-31,-43.95),M(-28,-36),M(-14.4,-36),'Silk racks',18)
 d.call(M(-50.95,-15.8),M(-41,-17.2),M(-27,-17.2),'Porter’s approach',18)
 d.call(M(-80.70,-21.83),M(-90,-7),M(-105,-7),'Hull in frame',18)
 d.label(*M(-61.5,-6.12),'5.00 axial walk',18,teal)
 d.label(*M(-45.6,-4.90),'Turn',18,teal)
 d.north(1623,344);d.scale(156,1500,q,20,4);d.label(665,1507,'1 : 250',19,ink)
 d.tx(*M(-26,12),'G O L D E N    H O R N',21,blue,'middle',F=serif)
 d.end();d.rect(*ext,clear,rule,1.2)
 x=1747;w=567
 d.small(x,252,'01   /   At ground level')
 for j,(f,t)in enumerate([('#9ccfc7','Connected path of the person’s centre'),(white,'Level landing and approach point'),('#876248','Posts, stock, racks and working space'),(och,'Low shutter opening out'),(stone,'Door opening in')]):
  y=307+j*41;d.rect(x,y-19,37,21,f,ink,1.2)
  if j==1:d.circ(x+30,y-9,5.5,teal,white,1.2)
  d.tx(x+52,y,t,21,ink)
 y+=44;d.line(x,y,2330,y,rule)
 d.subhead(x,y+59,'Nineteen level approaches',31)
 y=d.paragraph(x,y+104,'Every threshold has a clear rectangle across its full width. Front approaches are 1.20 m deep. The side door at M1 has 0.95 m. The open frames B1 and S2 are reached separately.',w,21,30,ink)
 d.small(x,y+41,'02   /   Narrowest margins')
 for i,(txt,val)in enumerate([('Roof edge to roof edge','1.84 m'),('W1 eave to stair','0.51 m'),('M4 eave to carrier lane','0.64 m'),('Hitching space to carrier lane','0.30 m'),('Low shutter to loose work','0.24 m'),('Tree reserve to grading limit','0.16 m')]):
  yy=y+96+i*43;d.tx(x,yy,txt,22,ink);d.tx(2323,yy,val,23,teal,'end',b=1)
 d.line(x,yy+35,2326,yy+35,rule)
 d.subhead(x,yy+93,'Check in the model',31)
 y=d.paragraph(x,yy+141,'Tests allow for the movement of all 94 leaves. Keep cargo inside the marked pockets and clear of the stair, gutters and pack lane. Check the terrain and final collision geometry again after dressing.',w,21,30,ink)
 d.tx(x,1541,'Values rounded down   /   geometric checks only',19,ash)
 d.save('11-Circulation')
if __name__=='__main__':eleven()
