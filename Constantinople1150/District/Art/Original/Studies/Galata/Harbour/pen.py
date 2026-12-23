"""Small SVG drafting primitives. Real sheet is 600 x 420 mm. All text remains editable."""
from basis import *
from html import escape
from PIL import ImageFont
from functools import lru_cache
import os, re, random, resvg_py
ink='#243e42';teal='#18645f';dark='#152f34';ash='#62736c';clay='#a4452c';tile='#b7583c';rus='#7c382c';tint='#ebc5a7';cream='#faf7f0';paper='#f8f5ec';gold='#ca8b2e';och='#eead4b';rule='#c8c8b7';wash='#f1ecdc';stone='#dac6a6';lichen='#a2af87';leaf='#657f60';water='#c4deda';sea='#54898b';panel='#ede8d9';wood='#986849';honey='#ebc07c';grey='#718078';grey2='#b0ada1';soft='#c5c0ae';clear='none';white='#fffdf7';blue='#27716e';moss='#617550';fade='#dfd6bb'
serif='Georgia';sans='Segoe UI';mono='Consolas'
def pts(ps):return ' '.join(f'{x:.2f},{y:.2f}'for x,y in ps)
def style(f=clear,c=clear,w=1,dash='',op=1):
 return f'fill="{f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' opacity="{op}"'if op!=1 else '')
def fnum(n):return f'{float(n):.2f}'.replace('-','−')
def znum(n):return f'{float(n):+.2f}'.replace('-','−')
def lab(n):return str(n).replace('-','−')
@lru_cache(1000)
def getfont(F,size,b):
 paths={'Georgia':'georgiab.ttf'if b else'georgia.ttf','Consolas':'consolab.ttf'if b else'consola.ttf','Segoe UI':'segoeuib.ttf'if b else'segoeui.ttf'}
 try:return ImageFont.truetype(os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts',paths[F]),int(size))
 except:return ImageFont.truetype('DejaVuSans.ttf',int(size))
def tw(t,size=22,F=sans,b=0):return getfont(F,size,b).getlength(str(t))
class Sheet:
 def __init__(self,id_,title,sub,tag):
  self.id=id_;self.nodes=[];self.boxes=[];self.i=0
  self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="600mm" height="420mm" viewBox="0 0 2400 1680" stroke-linejoin="round" stroke-linecap="round"><title>{escape(title)}</title>')
  self.add(f"""<defs>
  <pattern id="stone" patternUnits="userSpaceOnUse" width="26" height="14"><path d="M0 0H26M0 7H26M22 0V7M9 7V14" fill="none" stroke="{ink}" stroke-width="0.65" opacity=".35"/></pattern>
  <pattern id="fill" patternUnits="userSpaceOnUse" width="12" height="12"><path d="M-2 2L2 -2M0 12L12 0M10 14L14 10" fill="none" stroke="{wood}" stroke-width="1" opacity=".55"/></pattern>
  <pattern id="cut" patternUnits="userSpaceOnUse" width="8" height="8"><path d="M0 0L8 8" fill="none" stroke="{clay}" stroke-width=".95" opacity=".55"/></pattern>
  <pattern id="water" patternUnits="userSpaceOnUse" width="142" height="33"><path d="M10 6h31m4 0h9m18 18h23m8 0h5" stroke="{white}" stroke-width="1.2" opacity=".75"/></pattern>
  <pattern id="tile" patternUnits="userSpaceOnUse" width="14" height="10"><path d="M0 1Q7 3 14 1M0 0v10M7 0v10" fill="none" stroke="{rus}" stroke-width=".95" opacity=".5"/></pattern>
  <pattern id="timber" patternUnits="userSpaceOnUse" width="23" height="15"><path d="M0 0h23M3 4h11m-2 6h3" fill="none" stroke="{dark}" stroke-width=".75" opacity=".5"/></pattern>
  </defs>""")
  self.rect(0,0,2400,1680,cream)
  self.group('title')
  self.tx(64,55,'SYKAI    /    GALATA      •      GOLDEN HORN      /      c. 1150',20,teal,b=1,space=3.4)
  self.tx(63,120,title,56,dark,F=serif)
  self.tx(66,160,sub,24,ash)
  self.tx(2146,69,tag.upper(),22,teal,'end',b=1,space=2)
  self.tx(2146,109,'A  ·  WORKING QUAY',21,clay,'end',b=1,space=1.8)
  self.tx(2145,149,'Measured proposal     /     Issue 2',21,ash,'end')
  self.rect(2185,36,151,119,ink)
  self.tx(2260,124,id_,75,white,'middle',F=serif)
  self.line(62,184,2338,184,ink,2)
  self.line(62,1599,2338,1599,ink,2)
  self.tx(64,1640,'CONSTANTINOPLE 1150',20,ink,b=1,space=2.2)
  self.tx(389,1640,'Lower harbour   /   The working quay & market stair',21,ash)
  self.tx(2336,1640,'21 DEC 2026     /     METRES     /     ±0.00 GAME SEA     /     PRINT 600 × 420 mm AT 100%',19,ash,'end',b=1,space=1)
  self.end()
 def add(self,s):self.nodes.append(s)
 def rect(self,x,y,w,h,f=clear,c=clear,l=1,dash='',op=1,rx=0):
  if w<0:x+=w;w=-w
  if h<0:y+=h;h=-h
  self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" {style(f,c,l,dash,op)}/>')
 def line(self,x1,y1,x2,y2,c=ink,w=1.5,dash='',op=1):self.add(f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" {style(clear,c,w,dash,op)}/>')
 def poly(self,ps,f=clear,c=ink,w=1.5,dash='',op=1):self.add(f'<polygon points="{pts(ps)}" {style(f,c,w,dash,op)}/>')
 def lines(self,ps,c=ink,w=1.5,dash='',op=1):self.add(f'<polyline points="{pts(ps)}" {style(clear,c,w,dash,op)}/>')
 def path(self,p,f=clear,c=ink,w=1.5,dash='',op=1):self.add(f'<path d="{p}" {style(f,c,w,dash,op)}/>')
 def circ(self,x,y,r,f=clear,c=ink,w=1.5,dash='',op=1):self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" {style(f,c,w,dash,op)}/>')
 def group(self,name='',tr=''):
  self.i+=1
  self.add(f'<g id="{name}-{self.i}"'+(f' transform="{tr}"'if tr else '')+'>')
 def end(self):self.add('</g>')
 def clip(self,x,y,w,h):
  self.i+=1;cid='clip'+str(self.i);self.add(f'<clipPath id="{cid}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"/></clipPath><g clip-path="url(#{cid})">')
 def tx(self,x,y,t,size=22,c=ink,a='start',F=sans,b=0,space=0,angle=0,halo=0,bg=cream):
  extra=(f' transform="rotate({angle} {x:.2f} {y:.2f})"'if angle else '')+(f' paint-order="stroke" stroke="{bg}" stroke-width="{halo}"'if halo else '')
  self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{F}" font-size="{size}" font-weight="{700 if b else 400}" text-anchor="{a}" letter-spacing="{space}" fill="{c}"{extra}>{escape(str(t))}</text>')
 def paragraph(self,x,y,txt,width=460,size=22,gap=31,c=ash,b=0):
  lines=[]
  for para in txt.split('\n'):
   line=''
   for word in para.split():
    nxt=(line+' '+word).strip()
    if line and tw(nxt,size,sans,b)>width:lines.append(line);line=word
    else:line=nxt
   lines.append(line)
  for st in lines:self.tx(x,y,st,size,c,b=b);y+=gap
  return y
 def small(self,x,y,txt,c=teal,fs=19):self.tx(x,y,txt.upper(),fs,c,b=1,space=2.1)
 def label(self,x,y,txt,sz=21,c=ink,f=cream,a='middle',b=1):
  w=tw(txt,sz,sans,b)+14
  self.rect(x-(w/2 if a=='middle'else 0 if a=='start'else w),y-sz-2,w,sz+9,f,clear,op=.94,rx=3)
  self.tx(x+(7 if a=='start'else -7 if a=='end'else 0),y,txt,sz,c,a,b=b)
 def tag(self,x,y,txt,tint=ink,sz=20):
  self.rect(x-1.20*sz,y-.84*sz,2.40*sz,1.68*sz,tint,cream,1.1,rx=4)
  self.tx(x,y+.35*sz,txt,sz,cream,'middle',b=1)
 def subhead(self,x,y,txt,fs=31):self.tx(x,y,txt,fs,dark,F=serif)
 def hdim(self,x1,x2,y,txt,src=None,c=clay,sz=20,above=8):
  if src is not None:
   for i,x in enumerate((x1,x2)):
    v=src[i]if isinstance(src,(tuple,list))else src;self.line(x,v,x,y+(6 if y>v else -6),c,1)
  self.line(x1,y,x2,y,c,1.4)
  for x in [x1,x2]:self.line(x-5,y+5,x+5,y-5,c,2.2)
  if txt:self.tx((x1+x2)*.5,y-above,txt,sz,c,'middle',b=1,halo=5)
 def vdim(self,x,y1,y2,txt,src=None,c=clay,sz=20,right=False):
  if src is not None:
   for i,y in enumerate((y1,y2)):
    v=src[i]if isinstance(src,(tuple,list))else src;self.line(v,y,x+(6 if x>v else -6),y,c,1)
  self.line(x,y1,x,y2,c,1.4)
  for y in [y1,y2]:self.line(x-5,y+5,x+5,y-5,c,2.2)
  if txt:self.tx(x+(sz if right else -8),.5*(y1+y2),txt,sz,c,'middle',b=1,angle=-90,halo=5)
 def arrow(self,x1,y1,x2,y2,c=teal,w=2.4,s=10):
  a=atan2(y2-y1,x2-x1)
  self.line(x1,y1,x2,y2,c,w);self.poly([(x2,y2),(x2-s*cos(a-.43),y2-s*sin(a-.43)),(x2-s*cos(a+.43),y2-s*sin(a+.43))],c,c,.8)
 def call(self,tip,knee,end,txt,sz=21,c=ink,above=9):
  self.circ(*tip,3.5,c,cream,1);self.lines([tip,knee,end],c,1.55)
  self.tx(end[0],end[1]-above,txt,sz,c,'start'if end[0]<knee[0]else'end',b=1,halo=5)
 def level(self,x,y,txt,c=teal,side=1,fs=19):
  self.poly([(x,y),(x-7,y-11),(x+7,y-11)],c,c,1)
  self.line(x-9,y,x+9,y,c,1.7);self.tx(x+side*14,y-4,txt,fs,c,'start'if side>0 else'end',b=1,halo=4)
 def scale(self,x,y,p,len_m=20,n=4,fs=18):
  w=p*len_m/n
  for i in range(n):self.rect(x+i*w,y,w,9,ink if i%2==0 else cream,ink,1.4)
  for i in [0,1,n]:self.tx(x+i*w,y-8,f'{i*len_m/n:g}'+(' m'if i==n else ''),fs,ink,'middle',halo=4)
 def north(self,x,y):
  self.circ(x,y,41,cream,rule,1.25)
  self.group('north',f'rotate(10 {x} {y})')
  self.poly([(x,y-32),(x-11,y+25),(x,y+15)],ink,ink,1.6)
  self.poly([(x,y-32),(x+11,y+25),(x,y+15)],cream,ink,1.6)
  self.end()
  self.tx(x+12,y-50,'N',23,ink,'middle',b=1,halo=5)
 def save(self,fn,preview=True):
  svg='\n'.join(self.nodes+['</svg>'])
  path=datafile(fn+'.svg');path.write_text(svg,encoding='utf8')
  opt=dict(svg_string=svg,width=3000,height=2100,dpi=96)
  datafile(fn+'.png').write_bytes(resvg_py.svg_to_bytes(**opt))
  if preview:
   (root/'proof').mkdir(exist_ok=True)
   (root/'proof'/(fn+'.png')).write_bytes(resvg_py.svg_to_bytes(svg_string=svg,width=1500,height=1050,dpi=96))
  print(fn,flush=True)
def mapfn(x,y,q,a,b):
 def get(u,v):return (x+(u-a)*q,y+(v-b)*q)
 return get
def tree2(d,x,y,r,seed=19):
 rng=random.Random(seed);q=[(x+r*(.90+rng.random()*.17)*cos(i*pi/12),y+r*(.90+rng.random()*.17)*sin(i*pi/12))for i in range(24)]
 d.poly([(u+.24*r,v+.24*r)for u,v in q],ink,clear,op=.11)
 d.poly(q,'#adc098',leaf,1.4)
 d.circ(x-.13*r,y-.13*r,.70*r,'#bdcba3',leaf,.85)
 if r>20:
  for i in range(9):
   a=i*tau/9+rng.random()*.25;d.line(x,y,x+cos(a)*r*.76,y+sin(a)*r*.76,leaf,1.15)
  d.circ(x,y,r*.17,leaf,cream,1.2)
def archpts(x,y,w,h,r):
 return [(x-w/2,y)]+[(x-r*cos(t),y-h-r*sin(t))for t in np.linspace(0,pi,21)]+[(x+w/2,y)]
def human(d,x,y,p,c=ink):
 d.group('figure',f'translate({x:.3f} {y:.3f}) scale({p:.4f})')
 d.path('M-.055 -1.41L-.16 -1.29L-.22 -.84L-.16 -.815L-.083 -1.10L-.168 -.58L-.11 -.572L-.085 -.074L-.18 -.042L-.175 0L-.02 0L.015 -.553L.086 -.07L.076 0H.24L.22 -.04L.152 -.09L.103 -.585L.177 -.623L.096 -1.075L.18 -.931L.25 -.965L.128 -1.31L.061 -1.409Z',c,c,.009)
 d.circ(0,-1.55,.123,c,c,.01);d.line(-.076,-1.44,.07,-1.44,c,.105)
 d.line(-.115,-1.06,.097,-1.06,cream,.018);d.end()
def horse(d,x,y,p,c=ink,rider=True):
 d.group('horse',f'translate({x:.3f} {y:.3f}) scale({p:.4f})')
 d.path('M-.86 -1.37Q-.72 -1.68 -.39 -1.57Q-.18 -1.51 .36 -1.59L.78 -1.97L.90 -2.15L.91 -1.98L1.02 -2.12L1.01 -1.95L1.29 -1.56Q1.33 -1.423 1.18 -1.39L.90 -1.58L.81 -1.23Q.78 -1.05 .66 -.93L.62 -.49L.7 -.04H.79L.81 0H.59L.54 -.41L.48 -.835L.33 -.38L.26 -.047L.35 -.029L.34 0H.16L.22 -.41L.28 -.85Q-.09 -.74 -.46 -.91L-.51 -.66L-.70 -.44L-.74 -.05L-.64 -.024L-.62 0H-.86L-.80 -.54L-.69 -.8L-.82 -1.08L-.87 -.72L-1.08 -.46L-.965 -1.08Q-.96 -1.36 -.86 -1.37Z',c,c,.008)
 d.path('M-.67 -.98L-.48 -.46L-.44 -.04H-.24L-.31 -.08L-.36 -.48L-.43 -1.03Z',c,c,.008)
 d.path('M-.47 -1.535L-.36 -1.02L.25 -1.04L.35 -1.55Z',clay,cream,.016)
 if rider:
  d.path('M-.23 -1.51L-.10 -2.19L.03 -2.35L.16 -2.25L.17 -1.90L.56 -1.83L.54 -1.77L.10 -1.78L.10 -1.64L.38 -1.40L.25 -1.03L.34 -.97L.17 -.95L.24 -1.36L-.17 -1.46Z',c,c,.018)
  d.circ(.04,-2.48,.132,c,c,.01);d.line(.02,-2.34,.015,-2.26,c,.10)
  d.path('M.51 -1.8Q.99 -1.43 1.19 -1.54',clear,c,.016)
 d.end()
