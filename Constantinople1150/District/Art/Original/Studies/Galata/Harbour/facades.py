"""Architectural straightedge projections from module sections. All paths drawn directly in page space."""
from pen import *
from streets import *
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

sct=20.0;ca=cos(radians(23));sa=sin(radians(23));sb=sin(radians(34));cb=cos(radians(34));mapped=None;instance=None
def P(x,y,z):
 if instance:x,y=T(instance,x,y)
 if mapped:return mapped(x,y,z)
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
 r=radians(anchors[instance][2])if instance else 0
 a,c=(sin(phi-r),sb*cos(phi-r))if side else(cos(phi-r),-sb*sin(phi-r))
 return f'matrix({a:.5f} {c:.5f} 0 {cb:.5f} {tx:.3f} {ty:.3f})'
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
 sideX=sin(phi-radians(anchors[b['id']][2]))<0
 a,c,r,f=b['wall_plan'].bounds;cx,cy=b['centre_xy'];ff=b['ffl'];ez=ff+b['eaves'];hi=b['ridge_z'];g=b['kit'];tag=b['id']
 # Rear retaining skirts remain visible where they meet the terraced lane.
 if g not in 'SB':
  for side in [True,False]:
   width=b['depth']if side else b['width'];w=width*sct;h=b['eaves']*sct
   d.group('wall'+tag,face((r if sideX else a),cy,ff,True)if side else face(cx,f,ff))
   d.rect(-w*.5,-h,w,h,'#d7bd99'if side else'#f1deba',ink,1.4)
   d.rect(-w*.5,-sct*2.91,w,2.91*sct,'#ac9478'if side else '#d9bb92',ink,.9)
   d.rect(-w*.5,-sct*2.91,w,2.91*sct,'url(#stone)')
   if g in 'RH':d.rect(-w*.5,-sct*b['storey'],w,3.2,wood)
   for u in [.27,2.66,2.78]+([3.79,5.69]if g in 'RH'else []):
    d.line(-w*.5,-u*sct,w*.5,-u*sct,clay,.87)
   for o in openings:
    if o['kit']==g and o['face']==(('+X'if sideX else '-X')if side else'+Y'):
     if tag in ['M2','W3']and o['sill']>3 and not side:continue
     opening(d,o['offset']*sct,0,sct,o)
   d.end()
  if b['form']=='gable':
   ax=r if sideX else a
   patch([(ax,c,ez),(ax,f,ez),(ax,cy,hi-.17)],'#ceb18b',wood,1.3)
   stroke((ax,c,ez),(ax,f,ez),wood,2.1)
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
   for x in [-54.4,-54.1,-53.7,-53.2]:
    a0,b0=P(x,-13.32,ff);d.circ(a0,b0-6,5.6,tile,rus,.8);d.circ(a0,b0-11,3.2,rus,cream,.8)

def facade(sheet,tag,mapper,az,alt,scale_):
 global d,mapped,instance,phi,sct,sb,cb
 d=sheet;mapped=mapper;instance=tag;phi=radians(az);sb=sin(radians(alt));cb=cos(radians(alt));sct=scale_
 d.group('module-'+tag)
 house(by[tag])
 d.end();instance=None;mapped=None
