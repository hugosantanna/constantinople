"""Measured orthographic axonometric illustration drawn entirely as SVG paths."""
from elevations import *
from levels import stair_poly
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
def face(x,y,z,side=False):
 tx,ty=P(x,y,z)
 a,c=(sa,sb*ca)if side else(ca,-sb*sa)
 return f'matrix({a:.5f} {c:.5f} 0 {cb:.5f} {tx:.3f} {ty:.3f})'
def hull(a,r,c,m):
 v=np.linspace(0,pi,27)
 side=[(a+r*1.73*sin(t),c-m*cos(t))for t in v]+[(a-r*1.73*sin(t),c-m*cos(t))for t in v[::-1]]
 loop(side,.35,'#aa764d',wood,1.9);loop([(a+.86*(x-a),c+.9*(y-c))for x,y in side],.41,'#70432f',ink,1.2)
 for k in np.linspace(-.73,.73,5):
  w=r*1.36*sqrt(1-k*k)
  stroke((a-w,c+k*m,.45),(a+w,c+k*m,.45),stone,2.9)
def cover(a,b0,c,f,e,hi,form):
 left,right=a,c;yc=(b0+f)*.5;xc=(a+c)*.5
 if form=='long gable':
  scope=[(a,b0,e),(xc,b0,hi),(xc,f,hi),(a,f,e)];ridge=[(xc,b0,hi),(xc,f,hi)]
  patch([(xc,b0,hi),(c,b0,e),(c,f,e),(xc,f,hi)],'#b76042',rus,1.2)
  patch(scope,'#cb7554',rus,1.5)
  for x in np.arange(a+.17,c,.23):
   z=hi-(hi-e)*abs(x-xc)/(xc-a);stroke((x,b0,z),(x,f,z),rus,.69)
  for y in np.arange(b0+.35,f,.37):
   stroke((a,y,e),(xc,y,hi),rus,.55);stroke((xc,y,hi),(c,y,e),rus,.55)
 else:
  l=(f-b0)/2 if form=='hip'else 0
  pL=(a+l,yc,hi);pR=(c-l,yc,hi);ridge=[pL,pR]
  patch([(a,b0,e),(c,b0,e),pR,pL],'#a24d34',rus,1)
  if l:
   patch([(c,b0,e),(c,f,e),pR],'#dd8b64',rus,1)
   patch([(a,b0,e),pL,(a,f,e)],'#a9563d',rus,1)
   for h in np.arange(.3,l*2,.27):
    k=min(h,2*l-h)
    stroke((a,b0+h,e),(a+k,b0+h,e+(hi-e)*k/l),rus,.65)
  for x in np.arange(a+.14,c,.24):
   fx=min(1,(x-a)/l,(c-x)/l)if l else 1
   stroke((x,b0,e),(x,b0+(yc-b0)*fx,e+(hi-e)*fx),'#853d2e',.60)
  patch([(a,f,e),(c,f,e),pR,pL],'#d17b52',rus,1.25)
  for v in np.arange(.37,f-yc,.37):
   t=v/(f-yc);stroke((a+l*t,f-v,e+(hi-e)*t),(c-l*t,f-v,e+(hi-e)*t),tile,.67)
  for x in np.arange(a+.16,c,.24):
   fx=min(1,(x-a)/l,(c-x)/l)if l else 1
   stroke((x,f,e),(x,f+(yc-f)*fx,e+(hi-e)*fx),'#a04d37',.72)
  stroke((a,f,e),(c,f,e),rus,2.6)
 stroke(*ridge,'#833d2d',3.2);stroke(*ridge,'#ecad7d',1)
def house(b):
 a,c,r,f=b['wall_plan'].bounds;cx,cy=b['centre_xy'];ff=b['ffl'];ez=ff+b['eaves'];hi=b['ridge_z'];g=b['kit'];tag=b['id']
 # Rear retaining skirts remain visible where they meet the terraced lane.
 if g not in 'SB':
  for side in [True,False]:
   width=b['depth']if side else b['width'];w=width*sct;h=b['eaves']*sct
   d.group('wall'+tag,face(a,cy,ff,True)if side else face(cx,f,ff))
   d.rect(-w*.5,-h,w,h,'#d7bd99'if side else'#f1deba',ink,1.4)
   d.rect(-w*.5,-sct*2.91,w,2.91*sct,'#ac9478'if side else '#d9bb92',ink,.9)
   d.rect(-w*.5,-sct*2.91,w,2.91*sct,'url(#stone)')
   if g in 'RH':d.rect(-w*.5,-sct*b['storey'],w,3.2,wood)
   for u in [.27,2.66,2.78]+([3.79,5.69]if g in 'RH'else []):
    d.line(-w*.5,-u*sct,w*.5,-u*sct,clay,.87)
   for o in openings:
    if o['kit']==g and o['face']==('-X'if side else'+Y'):
     if tag in ['M2','W3']and o['sill']>3 and not side:continue
     opening(d,o['offset']*sct,0,sct,o)
   d.end()
  if b['form']=='gable':
   patch([(a,c,ez),(a,f,ez),(a,cy,hi-.17)],'#ceb18b',wood,1.3)
   stroke((a,c,ez),(a,f,ez),wood,2.1)
  if b['form']=='long gable':patch([(a,f,ez),(r,f,ez),(cx,f,hi-.17)],'#e5c79e',wood,1.3)
 else:
  patch([(a,c,ff),(r,c,ff),(r,c,ez),(a,c,ez)],'#775036',ink,1.4)
  loop(quad(a,c,r,f),ff,'#ad8d64',ash)
  for x,y in posts[tag]:
   stroke((x,y,ff),(x,y,ez),ink,5.9);stroke((x,y,ff),(x,y,ez),wood,4.1)
   stroke((x,y,ez-.88),(x+(.79 if x<cx else -.79),y,ez-.06),wood,3.2)
  patch([(a,f,ez),(r,f,ez),(cx,f,hi-.17)],'#d19763',ink,1.3)
  stroke((a,f,ez),(r,f,ez),wood,3)
  stroke((cx,f,hi-.17),(cx,f,ez),wood,2)
  if tag=='B1':
   d.group('newhull',face(cx,f-.3,ff));d.path('M-52 -35Q-49 -4 0 -5Q47 -4 52 -35Q0 -25 -52 -35Z','#be844f',ink,1.7)
   for rr in [1,2,3]:d.path(f'M{-50+rr*5} {-34+rr*6}Q0 {-1+rr*2} {50-rr*5} {-34+rr*6}',clear,wood,1.5)
   d.end()
 if tag in extras:
  ex=extras[tag];l,y0,h,y1=ex['bounds'];z=ff+ex['low'];zt=ff+ex['high'];zs=ff+ex['soffit']
  if 'oriel'in ex['use']:
   patch([(l,y1,zs),(l,y0,zs),(l,y0,z),(l,y1,z)],wood,ink)
   d.group('oriel'+tag,face(cx,y1,ff));d.rect((l-cx)*sct,-ex['low']*sct,(h-l)*sct,(ex['low']-ex['soffit'])*sct,'#e6ceab'if tag=='W3'else'#a9744e',wood,1.25)
   for o in openings:
    if o['kit']=='R'and o['sill']>3 and o['face']=='+Y':opening(d,o['offset']*sct,0,sct,o)
   d.end()
  else:
   for x,y in ex['posts']:stroke((x,y,ff),(x,y,z),wood,3.4)
  patch([(l,y0,zt),(h,y0,zt),(h,y1,z),(l,y1,z)]if tag!='M3'else[(l,y0,z),(h,y0,zt),(h,y1,zt),(l,y1,z)],tile,rus)
 cover(*b['roof_plan'].bounds,ez,hi,b['form'])
 for el in ([canopy,canopy['porch']]if tag=='M1'else [canopy['cooper']]if tag=='W1'else []):
  xa=min(t[0]for t in el['edge']);xb=max(t[0]for t in el['edge']);v=max(t[1]for t in el['edge']);z0=el.get('low_z',el.get('front_z'));zt=el.get('high_z',el.get('back_z'))
  for x,y in el['posts']:stroke((x,y,ff),(x,y,z0),wood,3)
  n=8
  for i in range(n):
   u=xa+i*(xb-xa)/n;u1=xa+(i+1)*(xb-xa)/n
   z1=z0-el.get('sag',0)*sin(i*pi/n);z2=z0-el.get('sag',0)*sin((i+1)*pi/n)
   patch([(u,f,zt),(u1,f,zt),(u1,v,z2),(u,v,z1)],(och if i%2 else honey)if el==canopy else tile,wood,.76)
  if el==canopy:
   for x in [-56.5,-55.8,-55.1,-54.4]:
    a0,b0=P(x,-13.32,ff);d.circ(a0,b0-6,5.6,tile,rus,.8);d.circ(a0,b0-11,3.2,rus,cream,.8)
def six():
 global d
 d=Sheet('06','The stepped waterfront','Orthographic axonometric from the south-west side of the landing. The pack lane passes behind the factor’s house and the silk yard.','Massing study')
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
 outline(quay,1.84,'#e6d4ad',wood)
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
 for el,g in zip(crosses,crossplan):outline(g,el['z'],'#e4d0a2',wood,.6)
 for tag,g in aprons.items():outline(g,by[tag[:2]]['ffl'],'#ead7b7',ash,.4)
 for g,z0 in [(dry,2.15),(silk,4.36),(westcourts[0],3.52),(westcourts[1],4.36)]:outline(g,z0,'#e9d8b8',wood)
 outline(drywalk,lambda x,y:L(x,y),stone,wood,.7)
 outline(westpath,lambda x,y:westz(y),stone,wood)
 route=sample[sample>81][::3]
 lane=[(*v,float(profile(t)))for v,t in zip(xy_at(route),route)]
 patch([(x+2,y,z)for x,y,z in lane]+[(x-2,y,z)for x,y,z in lane[::-1]],'#deb87b',clear)
 for k in [-2,2]:d.lines([P(x+k,y,z)for x,y,z in lane],wood,1.3)
 outline(turn,1.84,'#e7c891',wood,.85)
 ys=stair_poly()[:-1]+[(-16,1.84)]
 for (u,h),(v,k)in zip(ys,ys[1:]):
  patch([(-64,u,h),(-59,u,h),(-59,v,k),(-64,v,k)],'#f3dfb8'if v>u else '#b89b77',wood,.92)
 for m,b in [('silk',4.36),('hide',2.15)]:
  for a,c in racks[m]:
   v=a[1];l=a[0];r=c[0]
   for x in [l,r]:stroke((x,v,b),(x,v,b+2.48),wood,2.6)
   stroke((l,v,b+2.31),(r,v,b+2.31),wood,2.7)
   for j in range(4):
    u=l+.27+j*1.22
    patch([(u,v,b+2.31),(u+.98,v,b+2.31),(u+.91,v,b+.66),(u+.03,v,b+.58)],(tile if j<2 else och)if m=='silk'else stone,wood,.7)
 # Draw from the inland workshops towards the water.
 for tag in ['S2','S1','M4','W4','M3','M2','W3','B3','W2','B2','M1','W1','B1','T1']:
  house(by[tag])
 for i,k,tp,r in trees:
  if -97<tp.x<-15 and -33<tp.y<-5:
   x,y=P(tp.x,tp.y,L(tp.x,tp.y))
   d.line(x,y,x,y-40,wood,5)
   rng=random.Random(i)
   for j in range(7):
    u=x+cos(j*2.33)*r*6.4;v=y-r*11+sin(j*2.33)*r*4.8-j*3
    d.circ(u,v,r*rng.uniform(5.7,8.4),['#88a17c','#9fab7b','#7f9464','#bbc28c'][j%4],leaf,.85)
 for i,(x,y,h)in enumerate([(-60.8,-12,1.84),(-62.1,-11.6,1.84),(-60.4,-25,2.68),(-63.1,-33,3.52),(-62.4,-54,5.20),(-49,-8,1.84),(-68,-14,1.84),(-55,-11.7,1.84),(-61.9,12,1.32),(-34,-41,4.36),(-45,-34,3.36),(-45.2,-47,4.44),(-103,-12.7,2.15),(-77.6,-8.17,1.67),(-65.1,-10,1.84)]):
  human(d,*P(x,y,h),sct*cb,[ink,clay,teal,wood][i%4])
 horse(d,*P(-45.6,-5.7,1.84),sct*cb)
 for i,(p0,knee,end,txt) in enumerate([
  ((-71,-65,6.32),(505,328),(157,328),'Footpath to the shore track'),
  ((-45.6,-56,5.20),(1266,282),(881,282),'Pack lane    /    4 m clear'),
  ((-69.5,-37.10,7.84),(603,546),(247,546),'W3   Projecting loft'),
  ((-31,-42.35,6.55),(1884,403),(2234,403),'Sheltered silk court'),
  ((-26,-20,5.40),(2046,629),(2267,629),'Retained grove'),
  ((-101,-16,3.90),(289,933),(127,933),'Dry hides'),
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
