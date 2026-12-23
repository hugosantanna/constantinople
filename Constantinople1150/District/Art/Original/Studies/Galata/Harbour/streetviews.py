"""Matched station-point perspectives made with a straight-line projection in SVG."""
from pen import *
from streets import *
def view(d,frame,rev,up):
 x0,y0,width,height=frame
 X0=-61.5;Y0=-21.40 if up else +.80;Z0=4.33 if up else 3.49
 focus=520 if up else 748
 horizon=y0+height*(.637 if up else .651)
 def scale(y):return focus/max(.20,Y0-y)
 def proj(x,y,z):return x0+width*.5+(x-X0)*scale(y),horizon-(z-Z0)*scale(y)
 def line(a,b,c=ink,w=1,op=1):
  if max(a[1],b[1])<Y0-.18:d.line(*proj(*a),*proj(*b),c,w,op=op)
 def face(points,f,c=ink,w=1,op=1):
  # Clip crossing ground shapes on the near station line.
  pts=[]
  for p,q in zip(points,points[1:]+points[:1]):
   if p[1]<=Y0-.2:pts.append(p)
   if (p[1]<=Y0-.2)!=(q[1]<=Y0-.2):pts.append([a+(b-a)*(Y0-.2-p[1])/(q[1]-p[1])for a,b in zip(p,q)])
  if len(pts)>2:d.poly([proj(*p)for p in pts],f,c,w,op=op)
 def grade(g,z,c,l=.8):
  for loop in outlines(g):face([(x,y,z(x,y)if callable(z)else z)for x,y in loop],c,'#967e63',l)
 def figure(x,y,z,c=ink):
  xx,yy=proj(x,y,z);s=scale(y)
  d.poly([(xx+s*(.40+.63*cos(v)),yy+s*(.04+.075*sin(v)))for v in np.linspace(0,tau,18)],'#836143',clear,op=.26);human(d,xx,yy,s,c)
 def shop(k):
  b=by[k];a,c,r,f=b['wall_plan'].bounds;h=b['eaves'];g=b['kit'];cx,cy=b['centre_xy'];z0=b['ffl']
  def R(x,y):return T(k,x,y)if rev else (x,y)
  def P(x,y,z):return (*R(x,y),z+z0)
  def Q(points,col,c=ink,w=1,op=1):face([P(*p)for p in points],col,c,w,op)
  def L0(p,q,c=ink,w=1):line(P(*p),P(*q),c,w)
  localEye=rot(X0-anchors[k][0],Y0-anchors[k][1],-anchors[k][2])if rev else (X0-cx,Y0-cy)
  sx=1 if localEye[0]>0 else -1
  margin=sqrt(max(.03,scale(cy)/37))
  def wall(side,aa,bb,ey,lo,hi,br=False):
   def U(t,z):return ((r if sx>0 else a),t,z)if side else(t,ey,z)
   def R0(u,v,m,n,col,s=clear,sw=.75,op=1):Q([U(u,m),U(v,m),U(v,n),U(u,n)],col,s,sw,op)
   def R1(u,v,m,n,col=wood,sw=1):L0(U(u,m),U(v,n),col,sw)
   base=('#947051'if k=='M2'else '#ead2ad')if br else '#c9b18d'if side else'#f2dfbc'
   R0(aa,bb,lo,hi,base,ink,1.15)
   if not br:
    bh=2.74
    R0(aa,bb,lo,bh,'#b9a081'if side else'#dcc299')
    for n,m in enumerate(np.arange(.0,bh,.26)):
     R1(aa,bb,m,m,'#a18b70',.66)
     for t in np.arange(aa+.29+.33*(n%2),bb,.82):R1(t,t,m,min(m+.26,bh),'#a59074',.61)
    R0(aa,bb,0,.19,'#79624f');R0(aa,bb,2.64,2.75,'#a36946')
    if h>5:R0(aa,bb,2.92,3.04,wood)
   R0(aa,bb,hi-.43,hi,'#71563d',op=.27)
   R0(aa,bb,hi-.13,hi,'#624431')
   if br:
    R0(aa,bb,lo,lo+.20,wood,ink)
    for x in np.arange(aa+.10,bb,1.81):R0(x-.056,x+.056,lo,hi,'#63412b')
   facing=('+X'if sx==1 else '-X')if side else '+Y'
   for o in openings:
    if o['kit']!=g or o['face']!=facing:continue
    if not side and k in ('M2','W3')and br!=(o['sill']>3):continue
    u=(cy if side else cx)+o['offset'];v=o['clear_width']*.5;m=o['sill'];n=o['head_or_spring'];arch=o['arch_radius']
    if m<lo or n>hi:continue
    R0(u-v-.078,u+v+.078,max(m-.08,lo),n+.08,'#885e40',ink,.85)
    R0(u-v,u+v,m,n,dark)
    if arch:
     Q([U(u+arch*cos(t),n+arch*sin(t))for t in np.linspace(0,pi,19)],dark,clear)
     for t in np.linspace(0,pi,14)[:-1]:
      Q([U(u+j*cos(t+i),n+j*sin(t+i))for j,i in [(arch,0),(arch+.15,0),(arch+.15,.231),(arch,.231)]],clay,cream,.54)
    if m>0:
     for t in np.arange(u-v+.11,u+v,.205):R1(t,t,m,n,wood,1.65)
     R0(u-v-.14,u+v+.14,m-.08,m,'#876547')
     if br or k in ['W2','M1']:R1(u-v,u+v,n-.30,n-.30,honey,.88)
    elif o['kind']=='door':
     for t in np.arange(u-v,u+v-.02,.165):R0(t,min(t+.14,u+v),m,n,'#875634',ink,.43)
     for ht in [.50,n-.46]:R0(u-v,u+v,ht,ht+.062,dark)
    else:
     for i in [-1,1]:R1(u+v*i,u+(v-.43)*i,n-.57,n,wood,3.32*margin)
     R0(u-v+.04,u+v-.04,0,.16,'#5a4c38')
  if abs(localEye[0])>b['width']/2:
   wall(True,c,f,None,0,h)
   if b['form']=='gable':
    ax=r if sx>0 else a
    Q([(ax,c,h),(ax,f,h),(ax,cy,b['ridge']-.14)],'#b68e67',wood)
  if localEye[1]>b['depth']/2:wall(False,a,r,f,0,h)
  if b['form']=='long gable':
   Q([(a,f,h),(r,f,h),(cx,f,b['ridge']-.14)],'#e0c6a4',wood)
   L0((cx,f,h),(cx,f,b['ridge']-.14),wood,1.9)
  if k in extras:
   ex=extras[k];l,u,m,v=ex['bounds'];low=ex['soffit'];hh=ex['low'];back=ex['high']
   if 'oriel'in ex['use']:
    ax=m if sx==1 else l
    Q([(ax,u,low),(ax,v,low),(ax,v,hh),(ax,u,back)],wood,ink)
    Q([(l,u,low),(m,u,low),(m,v,low),(l,v,low)],'#644329',ink)
    for x in np.arange(l+.28,m,.76):L0((x,u,low-.50),(x,v-.15,low),wood,3.1*margin)
    wall(False,l,m,v,low,hh,True)
   else:
    for x,y in ex['posts']:L0((x,y,0),(x,y,hh),wood,4.6*margin)
   Q([(l,u,hh),(m,u,back),(m,v,back),(l,v,hh)]if k=='M3'else[(l,u,back),(m,u,back),(m,v,hh),(l,v,hh)],tile,rus)
  # Roof planes are projected from exactly the same eaves and ridges as the plan.
  la,yb,ra,ya=b['roof_plan'].bounds;rh=b['ridge'];ht=b['eaves']
  if b['form']=='long gable':
   for edge0 in (la,ra):
    sign=1 if edge0==ra else -1
    outside=(localEye[0]*sign-(ra-la)/2)*b['pitch']+Z0-z0-ht
    if outside>0:
     Q([(edge0,yb,ht),(edge0,ya,ht),(cx,ya,rh),(cx,yb,rh)],'#b66041',rus,1.15)
     for yy in np.arange(yb+.15,ya,.28):L0((edge0,yy,ht),(cx,yy,rh),rus,.85)
    elif sign==sx:
     Q([(edge0,yb,ht),(edge0,ya,ht),(r if sign>0 else a,f,ht),(r if sign>0 else a,c,ht)],'#744733',ink,1)
    Q([(edge0,ya,ht),(cx,ya,rh),(cx,f,rh-.17),(r if sign>0 else a,f,ht)],'#8e5135',wood,1)
    L0((edge0,ya,ht),(cx,ya,rh),rus,4.3*margin)
   if abs(localEye[0])*b['pitch']>rh+z0-Z0:L0((cx,yb,rh),(cx,ya,rh),rus,3.5)
  else:
   ds=(ya-yb)/2 if b['form']=='hip'else 0
   if ds and (abs(localEye[0])-(ra-la)*.5)*b['pitch']+Z0-z0-ht>0:
    xx=la if sx<0 else ra
    Q([(xx,yb,ht),(xx,ya,ht),(xx-ds*sx,cy,rh)],'#b65b3d',rus,1)
   visible=(localEye[1]-(ya-yb)*.5)*b['pitch']+Z0-z0-ht>0
   if visible:Q([(la,ya,ht),(ra,ya,ht),(ra-ds,cy,rh),(la+ds,cy,rh)],'#c97251',rus,1.35)
   if abs(localEye[0])>b['width']/2:
    x1,x2=(a,la)if sx<0 else(r,ra)
    Q([(x1,c,h),(x1,f,h),(x2,ya,h),(x2,yb,h)],'#845236',wood,1)
   Q([(a,f,h),(r,f,h),(ra,ya,h),(la,ya,h)],'#855036',wood,.9)
   for xx in np.arange(la+.12,ra,.26) if visible else []:
    k0=min(1,(xx-la)/ds,(ra-xx)/ds)if ds else 1
    L0((xx,ya,ht),(xx,ya+(cy-ya)*k0,ht+(rh-ht)*k0),'#994326',.93)
   for t in np.arange(.07,1,.123)if visible else []:
    y=ya+(cy-ya)*t;z=ht+(rh-ht)*t
    L0((la+ds*t,y,z),(ra-ds*t,y,z),'#9c492f',.74)
   if visible:L0((la+ds,cy,rh),(ra-ds,cy,rh),rus,2.4*margin)
   L0((la,ya,ht),(ra,ya,ht),wood,3*margin)
  for aw in ([canopy,canopy['porch']]if k=='M1'else[canopy['cooper']]if k=='W1'else[]):
   l=min(v[0]for v in aw['edge']);r1=max(v[0]for v in aw['edge']);y1=max(v[1]for v in aw['edge'])
   z1=aw.get('front_z',aw.get('low_z'))-z0;z2=aw.get('back_z',aw.get('high_z'))-z0
   for x,y in aw['posts']:
    L0((x,y,0),(x,y,z1),dark,6.9*margin);L0((x,y,0),(x,y,z1),wood,5.1*margin)
    L0((x,y,z1-.51),(x+(1 if x<cx else -1)*.45,y,z1),wood,2.8)
   for i in range(12):
    a0=l+i*(r1-l)/12;a1=l+(i+1)*(r1-l)/12
    z3=z1-aw.get('sag',0)*sin(pi*i/12);z4=z1-aw.get('sag',0)*sin(pi*(i+1)/12)
    Q([(a0,f,z2),(a1,f,z2),(a1,y1,z4),(a0,y1,z3)],(och if i%3 else honey)if k=='M1'and aw==canopy else tile,wood,.9)
    L0((a0,y1,z3),(a1,y1,z4),gold if aw==canopy else wood,3.4)
 d.clip(*frame);d.rect(*frame,'#dbe6dd')
 # Narrow strips of distant hill above a ground-colour lane.
 d.rect(x0,horizon-56,width,height,stone)
 rng=random.Random(16)
 for x in np.arange(x0-30,x0+width+50,19):
  y=horizon-rng.uniform(54,87)
  d.line(x,y,x,horizon-26,wood,2.3)
  for t in range(5):d.circ(x+rng.uniform(-16,16),y+rng.uniform(-14,14),rng.uniform(11,24),rng.choice(['#8d9d7d','#aeba8c','#a6b07f']),clear)
 for k in [4,3,2]if up else[4,3,2,1]:
  st=street[k-1];z0=st['lower']
  if k>1:
   for key in ('M'+str(k),'W'+str(k)):
    if rev:grade(patches[key+' yard'][0],z0,'#e8d4af')
    else:
     b=by[key];grade(box(b['left'],b['front'],b['right'],st['first_y']-1.8),z0,'#e8d4af')
  else:
   grade(landing.union(road.intersection(box(-47.6,-16,-43.6,-5.7)))if rev else quay,1.84,'#e2ccaa')
  c0=st['first_y'];top=st['upper']
  face([(-64,c0-10,top),(-59,c0-10,top),(-59,c0-1.90,top),(-64,c0-1.90,top)],'#f1e2c1',wood,.7)
  for j in range(6)[::-1]:
   y=c0-j*.38;z=z0+j*.14
   if j<5:face([(-64,y,z+.14),(-59,y,z+.14),(-59,y-.38,z+.14),(-64,y-.38,z+.14)],cream,wood,.75)
   face([(-64,y,z),(-59,y,z),(-59,y,z+.14),(-64,y,z+.14)],'#b49572','#6e614e',.9)
   for xx in np.arange(-63.78+.52*(j%2),-59,1.1):line((xx,y,z),(xx,y,z+.14),wood,.7)
  for key in ('M'+str(k),'W'+str(k)):shop(key)
  if k>=2:figure(-60.53 if k%2 else -62.71,st['first_y']-3.12,top,teal if k%2 else clay)
 lowest=2.68 if up else 1.84
 y0a=-28.8 if up else -18.8
 for x in [-64,-59]:line((x,y0a,lowest),(x,Y0-.5,lowest),wood,1.35,.62)
 for y in np.arange(y0a+.84,Y0-.2,.73):
  if y>=Y0-1:break
  line((-63.98,y,lowest),(-59.02,y,lowest),'#ac9474',.84,.60)
  for x in np.arange(-63.67+.4*rng.random(),-59.30,1.12):line((x,y,lowest),(x,y-.73,lowest),'#a38c72',.75,.65)
 if up:
  figure(-58.13,-27.06,2.68,ink);figure(-64.67,-26.03,2.68,wood)
 else:
  figure(-62.67,-23.02,2.68,teal);figure(-58.50,-13.44,1.84,ink);figure(-66.25,-11.37,1.84,teal)
  for k in range(5):
   x,y=proj(-71.45+.91*k,-12.10,1.84);p=scale(-12.10)
   d.rect(x-p*.32,y-p*.73,p*.64,p*.73,wood,ink,1.4,rx=4)
   for i in [.62,.26]:d.line(x-p*.32,y-p*i,x+p*.32,y-p*i,ink,1.65)
  for i in range(4):
   x,y=proj(-54.25+.39*i,-12.21+.09*i,1.84);p=scale(-12.21)
   d.group('jar',f'translate({x} {y}) scale({p})')
   d.path('M-.1 0Q-.38 -.57 -.14 -.62L-.10 -.72L.10 -.72L.14 -.62Q.38 -.57 .1 0Z',tile,rus,.021)
   d.line(-.12,-.73,.12,-.73,rus,.08);d.end()
 d.end();d.rect(*frame,clear,rule,1.3)
def ten():
 d=Sheet('10','From the quay and the first landing','Matched perspectives at a standing eye height of 1.65 m. Each pair looks up the stair along −Y from exactly the same position.','Street views')
 d.small(66,239,'Before     /     First scheme');d.small(1221,239,'After     /     Revised plots')
 for col in (0,1):
  for row in (0,1):
   x=66+col*1157;y=270+row*664
   view(d,(x,y,1110,554),col,row)
   s=[['The two eaves frame a straight approach.','The cooper’s hood turns toward the repair skiff.'],['The chandler and lodging close the upper street.','The two fronts fan apart at the stair landing.']][row][col]
   d.tx(x,y+591,s,22,ink,b=1)
   d.tx(x,y+624,('X −61.50   /   Y +0.80   /   Eye +3.49   /   73° horizontal'if not row else'X −61.50   /   Y −21.40   /   Eye +4.33   /   94° horizontal'),19,ash)
 d.save('10-StreetViews')
if __name__=='__main__':ten()
