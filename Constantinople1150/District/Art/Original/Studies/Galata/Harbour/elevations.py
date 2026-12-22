from pen import *
from streets import *
from facades import facade
def opening(d,x,y,q,o):
 r=o['arch_radius']*q;w=o['clear_width']*q;h=(o['head_or_spring']-o['sill'])*q;y-=o['sill']*q
 if r:
  for k in range(13):
   a=k*pi/13;t=(k+1)*pi/13
   d.poly([(x-cos(angle)*r0,y-h-sin(angle)*r0)for angle,r0 in [(a,r),(a,r+.16*q),(t,r+.16*q),(t,r)]],tile if k%3 else clay,cream,.7)
  d.poly(archpts(x,y,w,h,r),dark,rus,1.4)
  for s0 in [-1,1]:d.rect(x+s0*r-.04*q,y-h,.08*q,h,wood,ink,.8)
  d.line(x-r,y-.7*h,x+r,y-.7*h,honey,1.5)
  d.line(x,y,x,y-h-r,wood,1.8)
 else:
  d.rect(x-w*.5-.09*q,y-h-.11*q,w+.18*q,h+.11*q,stone,wood,.85)
  d.rect(x-w*.5,y-h,w,h,dark,ink,1.5)
  d.rect(x-w*.5-.13*q,y-h-.16*q,w+.26*q,q*.16,wood,ink,.8)
  if o['kind']=='door':
   for i in range(6):d.rect(x-w*.5+i*w/6,y-h+.06*q,w/6,h-.06*q,wood,dark,.75)
   for j in [.25,.73]:d.rect(x-w*.46,y-h*j,w*.92,.06*q,ink)
  elif o['sill']>0:
   for i in range(1,5):d.line(x-w*.5+i*w/5,y-h,x-w*.5+i*w/5,y,wood,max(q*.04,1))
   if 'vent'not in o['kind']:d.line(x-w*.5,y-h*.6,x+w*.5,y-h*.6,honey,1.6)
  else:
   d.line(x-w*.44,y-h,x-w*.44,y,wood,.085*q)
   d.line(x-w*.44,y-h*.72,x-w*.44+.54*q,y-h,wood,.096*q)
   d.line(x+w*.44,y-h,x+w*.44,y,wood,.085*q)
   d.line(x+w*.44,y-h*.72,x+w*.44-.54*q,y-h,wood,.096*q)
 if o['sill']>0:d.rect(x-w*.5-.16*q,y,w+.32*q,.12*q,stone,ink,1)
def roof(d,x,y,q,b,side=False):
 w=b['depth'if side else'width'];t=b['overhang'];a=(w/2+t)*q;e=y-b['eaves']*q;r=y-b['ridge']*q
 end=(b['form']=='gable'and side)or(b['form']=='long gable'and not side)
 if b['form']=='hip':h=min(a,(b['depth']*.5+t)*q)
 elif end:h=a
 else:h=0
 if end:
  d.poly([(x-a,e),(x,e-(e-r)),(x+a,e)],stone if b['kit']not in 'BS'else'#886145',ink,1.8)
  for i in range(1,9):
   v=(i-4.5)*a*.22
   d.line(x+v,e,x+v,r+abs(v)*(e-r)/a,wood,2)
  d.line(x-a,e,x,r,tile,.15*q);d.line(x,r,x+a,e,tile,.15*q)
 else:
  scope=[(x-a,e),(x-a+h,r),(x+a-h,r),(x+a,e)]
  d.poly(scope,'#c76b4b',rus,1.8)
  d.poly(scope,'url(#tile)',rus,.9)
  d.line(x-a+h,r,x+a-h,r,rus,.12*q)
  for l in [1,-1]:d.line(x+l*a,e,x+l*(a-h),r,rus,.06*q)
 d.rect(x-a,e,2*a,.094*q,rus,ink,.85)
 for xx in np.arange(x-a+t*q+.15*q,x+a-t*q-.01,.60*q):d.rect(xx,e+.09*q,.10*q,.12*q,wood,ink,.6)
def elev(d,x,y,q,b,face='+Y'):
 side=face in ('+X','-X');w=b['depth'if side else 'width'];h=b['eaves'];a=x-w*q*.5
 flip=-1 if face in ('+X','-Y')else 1
 d.rect(a,y-h*q,w*q,h*q,'#efe2c3',ink,2.1)
 d.rect(a,y-3*q,w*q,3*q,stone,ink,1)
 d.rect(a,y-3*q,w*q,3*q,'url(#stone)')
 for v in [.34,2.82,2.97]+([3.55,5.85]if h>5.9 else [3.21]):
  if v<h-.03:d.rect(a,y-v*q,w*q,.067*q,clay)
 if b['storey']:d.rect(a,y-b['storey']*q,w*q,.117*q,wood)
 for o in openings:
  if o['kit']==b['kit']and o['face']==face:opening(d,x+flip*o['offset']*q,y,q,o)
 roof(d,x,y,q,b,side)
 if side:return
 if b['id']=='M1':
  # Fabric profile, fall across its projection and relaxed centre.
  u=x-4.3*q;v=x+1.30*q
  ps=[(u,y-2.95*q),(v,y-2.95*q)]+[(u+(v-u)*a,y-(2.50-.16*4*a*(1-a))*q)for a in np.linspace(1,0,25)]
  d.poly(ps,och,wood,1.4)
  for t in np.linspace(.1,.95,8):
   d.line(u+(v-u)*t,y-2.94*q,u+(v-u)*t,y-(2.50-.16*4*t*(1-t))*q,honey,1.1)
  for a in [u+.23*q,v-.23*q]:d.rect(a-.07*q,y-2.57*q,.14*q,2.57*q,wood,ink,1)
 if b['id']in ['M1','W1']:
  z=canopy['porch']if b['id']=='M1'else canopy['cooper']
  xx=x-b['centre_xy'][0]*q
  for u,v in z['posts']:
   vx=xx+u*q;d.rect(vx-.08*q,y-2.63*q,.16*q,2.63*q,wood,ink,1.1)
   for k in [1,-1]:
    if min(t[0]for t in z['edge']) <u+.43*k<max(t[0]for t in z['edge']):d.line(vx,y-2*q,vx+.43*q*k,y-2.57*q,wood,.10*q)
  x1=min(t[0]for t in z['edge']);x2=max(t[0]for t in z['edge'])
  d.rect(xx+x1*q,y-3.08*q,(x2-x1)*q,(z['back_z']-z['front_z'])*q,tile,ink,1.35)
  d.rect(xx+x1*q,y-3.08*q,(x2-x1)*q,(z['back_z']-z['front_z'])*q,'url(#tile)')
def bent(d,x,y,q,b):
 w=b['width'];e=y-b['eaves']*q
 d.rect(x-.49*w*q,e,.98*w*q,y-e,'#d9c19e')
 for i in range(8):
  xx=x+(-.425+.121*i)*w*q;d.line(xx,e,xx,y,wood,1.1)
 for s1 in [-1,1]:
  a=x+s1*(w*.5-.12)*q
  d.rect(a-.12*q,e,.24*q,y-e,wood,ink,1.5);d.rect(a-.21*q,y-.20*q,.42*q,.2*q,stone,ink,1.3)
  d.line(a,e+1.03*q,a-s1*1.12*q,e+.15*q,ink,.20*q)
  d.line(a,e+1.03*q,a-s1*1.12*q,e+.15*q,wood,.137*q)
 d.rect(x-w/2*q,e,w*q,.24*q,wood,ink,1.3)
 roof(d,x,y,q,b)
 for j in [1,-1]:
  d.line(x+j*(w/2-.26)*q,e,x,e-1.48*q,wood,.18*q)
 d.line(x,e,x,e-1.48*q,ink,.23*q);d.line(x,e,x,e-1.48*q,wood,.16*q)
def fore(d):
 q=40;y=599;X=lambda x:170+(x+84.5)*q
 d.small(67,232,'01   /   Waterfront    •    front elevation    •    1 : 100')
 d.tx(2333,232,'Looking inland along −Y     /     First row only',20,ash,'end')
 d.rect(X(-85.5),y,X(-39)-X(-85.5),74,stone,ink,1.8)
 d.rect(X(-85.5),y,X(-39)-X(-85.5),74,'url(#stone)')
 d.rect(X(-85.5),y+59,X(-39)-X(-85.5),16,sea,clear,op=.23)
 d.rect(X(-83.30),y-2,5.20*q,77,'#ddc7a3',wood,1.6)
 for u in [-81.8,-79.6]:d.rect(X(u)-4.4,y,8.8,74,wood,ink,1.1)
 d.label(X(-80.7),y+54,'Skids',16,ink)
 d.line(69,y+73.6,2333,y+73.6,sea,2.55)
 for x in [-76.9,-65.2,-57.8,-48,-39]:
  d.line(X(x),y,X(x),y+73,wood,2)
 for i,x in enumerate([-74.6,-66,-57.4,-51.6,-39.5]):
  d.rect(X(x)-5,y-20,10,20,wood,ink,1.3)
  d.rect(X(x)-7,y-18,14,3,ink)
 for tg in ['B1','W1','M1']:
  b=by[tg];x=X(b['centre_xy'][0])
  if tg=='B1':
   bent(d,x,y,q,b)
   d.path(f'M{x-70} {y-66} q5 48 70 49 q65 -1 70 -49 Q{x} {y-42} {x-70} {y-66}Z','#aa7547',ink,1.4)
   d.path(f'M{x-69} {y-59} q10 46 69 41 q59 -4 69 -41',clear,ink,2.5)
   for k in [-1,1]:d.line(x+24*k,y,x+17*k,y-20,wood,5)
  elif tg=='W1':
   facade(d,tg,lambda xx,yy,zz:(X(xx),y-q*(zz-1.84)),0,0,q)
   a,c0,h,f0=walls[tg].bounds
   d.hdim(X(a),X(h),714,f"W1 projected   /   {h-a:.2f}",y+75,sz=19);continue
  else:elev(d,x,y,q,b)
  d.hdim(X(b['left']),X(b['right']),714,f"{tg}   /   {b['width']:.2f}",y+75,sz=20)
 for i in range(24):
  yy=y-(i+1)*.14*q;d.line(X(-64),yy,X(-59),yy,ash,1.25)
  if i%6==5:d.line(X(-64),yy,X(-59),yy,ink,2.9)
 d.hdim(X(-64),X(-59),714,'5.00',y+75)
 d.hdim(X(-47.6),X(-43.6),714,'4.00',y+75)
 d.label(X(-61.5),y-161,'Stair',20,ink)
 human(d,X(-65.06),y,q,teal);human(d,X(-60.41),y-.84*q,q,teal)
 horse(d,X(-45.6),y,q)
 d.level(X(-43.2),y,'+1.84');d.level(X(-38.2),y+73.6,'±0.00',sea)
 d.level(X(-48.0),y-6.3*q,'+8.14')
 d.call((X(-53.4),y-8.001*q),(X(-50.0),270),(X(-46.5),270),'Ridge +9.841',20,clay)
 d.call((X(-56.7),y-2.74*q),(X(-60.2),331),(X(-64),331),'Ochre shade',20,clay)
 d.call((X(-70),y-3.55*q),(X(-72),325),(X(-75),325),'W1   /   +11°     eaves +5.39',19)
 d.scale(2105,713,q,4,4)
def returnside(d):
 q=80;cx=688;y=1480
 X=lambda r:cx-r*q
 Y=lambda h:y-h*q
 d.small(66,796,'02   /   M1      •      Pack lane return      •      1 : 50')
 d.tx(68,835,'Looking toward −X. The quay lies to the left.',21,ash)
 d.poly([(X(8.1),y),(X(3.6),y),(X(-3.6),y),(X(-3.6),Y(.84)),(X(-5.6),Y(.84)),(X(-5.6),y+42),(X(8.1),y+42)],stone,ink,1.65)
 elev(d,cx,y,q,by['M1'],'+X')
 d.rect(X(3.05),Y(3.14),6.2*q,.11*q,wood,clear,op=.45)
 for a in [7.38,5.24]:
  d.rect(X(a)-6,Y(2.54),12,2.54*q,wood,ink,1.2)
 d.poly([(X(3.6),Y(2.95)),(X(7.6),Y(2.5)),(X(7.6),Y(2.41)),(X(3.6),Y(2.86))],och,wood,1.65)
 d.poly([(X(3.6),Y(3.08)),(X(5.42),Y(2.66)),(X(5.42),Y(2.54)),(X(3.6),Y(2.96))],tile,rus,1.6)
 d.line(X(5.24),Y(2.06),X(4.73),Y(2.69),wood,9)
 human(d,X(6.44),y,q,ink)
 d.level(X(-3.82),Y(.84),'+2.68',teal)
 d.level(X(7.89),y,'+1.84',teal)
 d.hdim(X(3.6),X(-3.6),1560,'7.20',y+42)
 d.hdim(X(7.6),X(3.6),1560,'4.00',y+42)
 d.vdim(1078,y,Y(6.3),'6.30 eaves',X(-4.05),right=True)
 d.vdim(1078,Y(6.3),Y(8.001),'1.701',X(-4.05),right=True)
 d.call((X(7.6),Y(2.5)),(153,1164),(343,1164),'Linen edge +4.34',19,clay)
 d.call((X(5.26),Y(2.66)),(283,1070),(79,1070),'Tiled porch',19)
def cross(d):
 q=80;cx=1845;y=1480
 X=lambda r:cx-r*q
 Y=lambda h:y-h*q
 d.small(1220,796,'03   /   B–B    •    Vertical section through M1    •    1 : 50')
 xL=X(3.6);xR=X(-3.6)
 d.rect(X(7.70),y,X(-5.6)-X(7.70),42,stone)
 d.rect(X(7.70),y,X(-5.6)-X(7.70),42,'url(#fill)')
 d.line(X(7.70),y,X(-5.6),y,ink,2.6)
 d.poly([(xR,y),(xR,Y(.84)),(X(-5.6),Y(.84)),(X(-5.6),y)],stone,ink,1.6)
 # Cut the porter's bay at X=0. The section reaches an unbroken upper pier.
 for a,w,base,top in [(-3.6,.45,0,3.30),(3.15,.45,2.68,3.3),(-3.6,.28,3.3,6.3),(3.32,.28,3.3,6.3)]:
  d.rect(X(a+w),Y(top),w*q,(top-base)*q,ink,ink,1.4)
 for a in [-3.65,3.07]:d.rect(X(a+.58),y,.58*q,34,ink)
 for x0,x1 in [(-3.32,-3.14),(-1.82,3.32)]:d.rect(X(x1),Y(3.3),(x1-x0)*q,.26*q,wood,ink,1.5)
 d.rect(X(-1.93),Y(1.65),1.1*q,.14*q,wood,ink,1.7)
 d.line(X(-1.93),Y(1.65),X(-3.03),Y(1.65),ink,3)
 d.line(X(-1.82),Y(3.3),X(-1.82),Y(4.27),wood,6)
 d.circ(X(-1.82),Y(4.27),4,wood,ink)
 d.line(X(3.6),Y(6.3),X(-3.6),Y(6.3),wood,16)
 for s0 in [-1,1]:
  d.line(X(4.05*s0),Y(6.3),X(0),Y(8.001),ink,15)
  d.line(X(4.05*s0),Y(6.3),X(0),Y(8.001),tile,9)
 d.line(X(0),Y(6.3),X(0),Y(8.001),wood,11)
 d.rect(xL,Y(.07),xR-xL,.07*q,stone,ink,1)
 d.line(X(3.6),Y(2.95),X(7.60),Y(2.34),gold,5);d.line(X(7.38),Y(2.5),X(7.38),y,wood,8,'7 5')
 human(d,X(.10),y,q);human(d,X(1.72),Y(3.30),q,teal)
 d.level(X(5.6),y,'+1.84');d.level(X(.28),Y(3.3),'+5.14')
 d.level(X(4.64),Y(6.30),'+8.14',teal,-1)
 d.tx(X(1.15),Y(6.70),'42% pitch',18,wood,'middle')
 d.tx(X(-.27),Y(4.45),'Upper room',22,ink,'middle')
 d.tx(X(-1.1),Y(2.18),'Back stair',19,ash,'middle')
 d.tx(X(5.40),Y(1.38),'2.34 min.',18,clay,'middle',b=1)
 d.hdim(xL,xR,1560,'7.20   /   6.30 clear',y+42)
 d.vdim(2232,Y(3.30),y,'3.30',xR)
 d.vdim(2232,Y(6.30),Y(3.30),'3.00',xR)
 d.vdim(2311,Y(8.001),y,'8.001 overall',None)
 d.call((xL+10,Y(3.06)),(1438,1091),(1230,1091),'0.26 floor zone',19)
 d.call((xL+12,Y(5.9)),(1425,911),(1250,911),'0.28 upper',19)
def elevations():
 d=Sheet('04','From the water and the pack lane','The turned cooper’s shop gives the stair a tapered forecourt. The two faces of M1 still meet the pack lane and quay squarely.','Elevations & cut')
 fore(d);d.line(63,753,2336,753,rule,1.5);d.line(1169,778,1169,1577,rule,1.6)
 returnside(d);cross(d);d.save('04-Elevations')
if __name__=='__main__':elevations()
