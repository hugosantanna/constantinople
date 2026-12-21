from elevations import *
def stair_poly():
 path=[(-57.50,5.2)]
 for f in street[::-1]:
  for i in range(6):
   v=f['top_y']+.38*i;h=f['upper']-.14*i
   path.extend([(v,h),(v,h-.14)])
 return path+[(4,1.84)]
def street_section(d):
 q=4000/150;X=lambda n:94+(n+58)*q;Y=lambda n:680-n*q;P=lambda a,b:(X(a),Y(b))
 d.small(65,236,'01   /   A–A   •   Market street on X −61.50     •     1 : 150    both axes')
 d.tx(2328,236,'Inland to the left     /     Golden Horn to the right',21,ash,'end')
 for b in [by['M4'],by['M3'],by['M2'],by['M1']]:
  # Show the uphill cut through the stair. The façades beyond are projected lightly.
  x=X(b['centre_xy'][1]);y=Y(b['ffl']);elev(d,x,y,q,b,'-X')
  if b['id']in extras:
   ex=extras[b['id']];a,c,h,f=ex['bounds']
   if b['id']=='M2':
    d.rect(X(c),Y(b['ffl']+ex['low']),(f-c)*q,(ex['low']-ex['soffit'])*q,wood,ink,1.3)
    d.line(X(c),Y(b['ffl']+ex['high']),X(f),Y(b['ffl']+ex['low']),tile,4)
   if b['id']=='M3':
    for a0,b0 in ex['posts']:d.line(X(b0),Y(b['ffl']+ex['low']),X(b0),y,wood,4)
    d.rect(X(c),Y(b['ffl']+ex['high']),(f-c)*q,(ex['high']-ex['low'])*q,tile,ink,1.2)
  if b['id']=='M1':
   d.line(X(-17),Y(4.79),X(-13),Y(4.34),gold,5)
   d.line(X(-13.22),Y(4.34),X(-13.22),y,wood,3.6)
 d.rect(63,260,1430,358,cream,op=.28)
 for id_ in ['M4','M3','M2','M1']:
  b=by[id_];x=X(b['centre_xy'][1]);y=Y(b['ridge_z'])
  d.tag(x,y-26,id_,ash,18)
 path=stair_poly()
 earth=[(v,L(-61.5,v))for v in np.linspace(-57.5,17.5,361)]
 d.poly([P(*p)for p in earth]+[P(17.5,-3.1),P(-57.5,-3.1)],'#ded2ba',clear)
 d.poly([P(*p)for p in path]+[P(4,L(-61.5,4))]+[P(v,h)for v,h in earth[::-1]if v<=4],tint,clear,op=.85)
 d.poly([P(*p)for p in path]+[P(4,L(-61.5,4))]+[P(v,h)for v,h in earth[::-1]if v<=4],'url(#fill)',clear)
 d.poly([P(4,0),P(17.5,0)]+[P(v,h)for v,h in earth[::-1] if v>=4],water,clear)
 d.line(*P(4,0),*P(17.5,0),sea,2.2)
 d.lines([P(v,h)for v,h in earth],leaf,2.5,'8 4')
 d.lines([P(*t)for t in path],ink,4.2)
 d.rect(X(3.12),Y(1.84),.88*q,2.65*q,ink)
 d.rect(X(3.12),Y(1.84),.88*q,2.65*q,'url(#stone)')
 deck=lambda y:1.84-.10*max(0,min(y,9.2)-4)
 for y in [4.15,6.65,9.2,12.15,15]:
  d.line(X(y),Y(deck(y)),X(y),Y(max(-3.05,L(-61.5,y)-1.20)),wood,6.8)
  d.line(X(y),Y(deck(y)),X(y),Y(L(-61.5,y)),ink,1.65)
 d.lines([P(y,deck(y))for y in [4,9.2,15.2]],wood,7.5)
 d.lines([P(y,deck(y))for y in [4,9.2,15.2]],dark,1.7)
 for f in street:
  c=(f['first_y']+f['top_y'])/2
  d.label(*P(c,f['lower']-1.29),f['id'],18,clay)
 for i,v in enumerate(crosses):
  x,y=P(v['y']-1.20,v['z']);d.level(x,y,znum(v['z']),teal,1,18)
  human(d,X(v['y']+1.6),y,q,ink)
  if i<3:d.hdim(X(v['y']-10),X(v['y']),800,'10.00',767,sz=18)
 human(d,X(-10),Y(1.84),q,teal)
 d.level(*P(-7.7,1.84),'+1.84');d.level(*P(11.2,1.32),'+1.32')
 d.call(P(-4,L(-61.5,-4)),P(-5,-1.38),P(-16,-1.38),'Model ground',18,moss)
 d.hdim(X(-18.8),X(4),800,'22.80   •   first riser to edge',767,sz=18)
 d.hdim(X(4),X(9.2),800,'5.20',767,sz=18)
 d.hdim(X(9.2),X(15.20),800,'6.00',767,sz=18)
 d.level(*P(16.30,0),'±0.00',sea)
 d.subhead(1626,311,'Landing in two parts',32)
 y=d.paragraph(1627,358,'New timber deck 3.20 wide. The first 5.20 falls 0.52 to the level berth. Keep both fishing stages and the chain unchanged.',656,22,31)
 d.tx(1628,y+19,'RAMP   1 : 10      /      HEAD   6.00      /      Z +1.32',19,clay,b=1,space=1.1)
 d.call(P(7.1,deck(7.1)),P(6,4.60),P(16,4.60),'Plank transition',18)
 d.scale(2143,779,q,5,5)
def stair_detail(d):
 q=160;x=156;X=lambda m:x+q*m;Y=lambda h:1120-h*q
 d.small(66,890,'02   /   Stone flight   •   Repeat F1 to F4   •   1 : 25')
 ps=[(X(-.44),Y(0))]
 for k in range(6):
  ps.extend([(X(.38*k),Y(.14*k)),(X(.38*k),Y(.14*(k+1)))])
 ps.append((X(2.66),Y(.84)))
 d.poly(ps+[(X(2.66),Y(-.23)),(X(-.44),Y(-.23))],stone,ink,2)
 d.poly(ps+[(X(2.66),Y(-.23)),(X(-.44),Y(-.23))],'url(#fill)',ink,1.2)
 for k in range(6):
  d.rect(X(.38*k),Y(.14*(k+1)),.38*q,.14*q,'#f3d5ad',ink,1.25)
 d.lines(ps,ink,2.9)
 d.hdim(X(0),X(1.90),945,'1.90   /   5 × 0.38',None,sz=19)
 d.vdim(X(2.94),Y(0),Y(.84),'0.84',None,sz=18)
 d.tx(692,992,'Six rises of 0.14',24,ink,b=1)
 d.paragraph(692,1030,'Four flights gain 3.36. Leave 8.10 between flights, including each 3 m cross street. Landings drain toward side channels outside the clear five metres.',572,21,30)
 d.hdim(1362,1630,947,'5.00 clear',None,sz=18)
 d.rect(1362,1000,268,78,stone,ink,1.4);d.rect(1362,1000,268,78,'url(#fill)')
 d.rect(1362,990,268,10,white,ink,1.6)
 for j in [1346,1630]:d.rect(j,988,16,90,ink);d.rect(j+4,989,8,14,water)
 human(d,1410,990,4000/75)
 d.tx(1494,1112,'Cheeks outside tread width',18,ash,'middle')
 d.tx(1494,1144,'Cross cut   /   1 : 75',18,teal,'middle',b=1)
def road_profile(d):
 x=84;q=10;Y=lambda z:1514-(z-1)*30;X=lambda s:x+s*q
 d.small(66,1221,'03   /   Carrier lane    •   Horizontal   1 : 400    /    Rise shown at 3×')
 P=lambda a,b:(X(a),Y(b))
 for z0 in [2,4,6,8]:
  d.line(*P(0,z0),*P(length,z0),rule,1.2)
  d.tx(75,Y(z0)+5,str(z0),17,ash,'end')
 for t0 in range(0,161,20):
  d.line(*P(t0,1),*P(t0,9.5),rule,1,'5 6')
  d.tx(X(t0),1546,str(t0),18,ink,'middle')
 ref=[(float(t0),L(*p0))for t0,p0 in zip(sample,rxy)]
 d.lines([P(t0,z0)for t0,z0 in ref],leaf,5.5,'6 5')
 d.lines([P(t0,profile(t0))for t0 in sample],clay,2.65)
 for t0,lab0 in [(0,'+9.395'),(66,'Wooded bend'),(L0+11,'+5.20'),(length,'+1.84')]:
  u,v=P(t0,profile(t0));d.circ(u,v,4,ink,white,1);d.tx(u,v-16,lab0,19,teal,'start'if t0==0 else'end'if t0==length else 'middle',b=1,halo=4)
 d.tx(887,1576,'Distance from the ridge join in metres',18,ash,'middle')
 d.line(1249,1255,1293,1255,leaf,4.5,'8 5');d.tx(1305,1261,'Ground',18,ash)
 d.line(1478,1255,1522,1255,clay,3.2);d.tx(1533,1261,'Lane',18,ash)
def five():
 d=Sheet('05','One climb, two ways up','Four level crossings join the pedestrian stair to the carrier route. All Z values use the same game sea datum.','Ground & gradients')
 street_section(d);d.line(65,845,2333,845,rule);stair_detail(d)
 d.line(65,1184,1722,1184,rule);road_profile(d)
 d.line(1760,873,1760,1565,rule);x=1800
 d.small(x,894,'Lane checks    /    4 m clear')
 yy=958
 for item,v in [('Length to court','160.45 m'),('Maximum descent','9.64%'),('Smallest bend radius','18.50 m'),('Maximum cut along lane','0.41 m'),('Maximum fill along lane','0.39 m'),('Stair to lane level error','0.00 m')]:
  d.tx(x,yy,item,22,ink);d.tx(2322,yy,v,22,teal,'end',b=1);yy+=48
 d.line(x,yy-10,2322,yy-10,rule)
 yy=d.paragraph(x,yy+36,'Bilinear samples of the 2 m game grid at five offsets across the lane. The centre grade matches the incoming −9.09% at the ridge join.',521,21,29)
 d.paragraph(x,yy+21,'Above the last stair, a 3 m footpath bends left to the old shore track. It rises 1.28 over 16.88 at 7.56% on average.',521,21,29)
 d.save('05-Ground')
if __name__=='__main__': five()
