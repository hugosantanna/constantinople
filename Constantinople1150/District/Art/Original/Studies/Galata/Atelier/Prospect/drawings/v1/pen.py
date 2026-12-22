"""2D vector drafting. A 600 x 400 mm sheet uses four drawing units per mm."""
from pathlib import Path
import os,html,math
from functools import lru_cache
from contextlib import contextmanager
from PIL import ImageFont
import resvg_py
from survey import BASE

INK='#142f36';TEXT='#274448';SUB='#50665f';SEA='#377e83';DEEP='#19545b';SAND='#efdfc1';TEAL='#14716d';RUST='#aa462c'
WHITE='#fffcf4';BONE='#faf6ec';RULE='#bebda9';WARM='#b77146';TERRA='#af5739';BRASS='#d49e46';SLATE='#526775';HERB='#657855'
DARK='#0d202e';LIGHT='#c9dddf';SMOKE='#899b9e';AMBER='#ffbd60';NONE='none'
SER='Georgia';SANS='Segoe UI';MONO='Consolas'
def pts(seq):
    return ' '.join(f'{x:.2f},{y:.2f}'for x,y in seq)
def paint(fill,stroke,w,alpha=1,dash=''):
    return f'fill="{fill}" stroke="{stroke}" stroke-width="{w}"'+(f' opacity="{alpha}"' if alpha!=1 else '')+(f' stroke-dasharray="{dash}"' if dash else '')
def hexmix(a,b,t):
    return '#'+''.join(f'{round((1-t)*int(a[i:i+2],16)+t*int(b[i:i+2],16)):02x}'for i in [1,3,5])
@lru_cache(maxsize=200)
def font(size,f,b):
    name={SER:('georgia','georgiab'),SANS:('segoeui','segoeuib'),MONO:('consola','consolab')}[f][int(bool(b))]
    path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/(name+'.ttf')
    return ImageFont.truetype(str(path),size)
def width(t,s=22,f=SANS,b=False):
    return font(int(s),f,b).getlength(str(t))
def num(z,d=1,sgn=False):
    return (f'{z:+.{d}f}' if sgn else f'{z:.{d}f}').replace('-','−')
def tokens(code,attr):
    return f'<g id="{code}" {attr}>'

class Sheet:
    def __init__(self,nn,title,intro,kind,foot):
        self.i=0;self.nn=nn;self.v=[];self.bad=[]
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="600mm" height="400mm" viewBox="0 0 2400 1600" stroke-linejoin="round" stroke-linecap="round"><title>{html.escape(title)}</title>')
        self.add('''<defs>
        <pattern id="waves" width="138" height="40" patternUnits="userSpaceOnUse"><path d="M4 8h45m8 0h10M81 27h24m6 0h7" stroke="#ecfaf7" stroke-width="1.1" opacity=".55"/></pattern>
        <pattern id="cut" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 10L10 0" stroke="#86512e" stroke-width="1.2" opacity=".58"/></pattern>
        <pattern id="bands" width="36" height="15" patternUnits="userSpaceOnUse"><path d="M0 0h36M0 7h36M12 0v7m16 0v8" stroke="#8c694b" stroke-width=".95" opacity=".5"/></pattern>
        <pattern id="tiles" width="10" height="16" patternUnits="userSpaceOnUse"><path d="M0 0q5 4 10 0M0 0v16" stroke="#5e302b" fill="none" opacity=".36" stroke-width="1.1"/></pattern>
        <pattern id="rock" width="37" height="23" patternUnits="userSpaceOnUse"><circle cx="9" cy="15" r="1.1" fill="#b19466"/><circle cx="31" cy="7" r=".8" fill="#b19466"/></pattern>
        <pattern id="plank" width="12" height="9" patternUnits="userSpaceOnUse"><path d="M0 0h12" stroke="#633c27" stroke-width=".9" opacity=".48"/></pattern>
        <linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1a30"/><stop offset=".75" stop-color="#344e69"/><stop offset="1" stop-color="#7c92a0"/></linearGradient>
        <linearGradient id="air" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c7dce0"/><stop offset="1" stop-color="#f7ddbb"/></linearGradient>
        <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#98baba"/><stop offset="1" stop-color="#49767b"/></linearGradient>
        <linearGradient id="deep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#20374d"/><stop offset="1" stop-color="#0e1d2a"/></linearGradient>
        <radialGradient id="wick"><stop offset="0" stop-color="#ffbf45" stop-opacity=".77"/><stop offset=".33" stop-color="#ff8229" stop-opacity=".30"/><stop offset="1" stop-color="#ff7c20" stop-opacity="0"/></radialGradient>
        </defs>''')
        self.rect(0,0,2400,1600,BONE)
        with self.group('folio'):
            self.line(65,34,2335,34,INK,2)
            self.tx(66,75,'CONSTANTINOPLE  1150     /     GALATA',21,TEAL,b=True,sp=2.6)
            self.tx(64,139,title,58,INK,f=SER)
            self.tx(68,181,intro,24,SUB)
            self.tx(2156,80,kind.upper(),22,DEEP,'end',b=True,sp=2)
            self.tx(2156,127,'B     /     WORKING HARBOUR',21,RUST,'end',b=True,sp=1.75)
            self.tx(2156,176,'Measured study   ·   Issue 1',22,SUB,'end')
            self.rect(2196,54,139,127,DEEP)
            self.tx(2265,143,f'{nn:02}',72,WHITE,'middle',SER)
            self.line(65,206,2335,206,INK,1.7)
            self.line(65,1520,2335,1520,INK,1.7)
            self.tx(65,1563,'GOLDEN HORN',19,DEEP,b=True,sp=2.8)
            self.tx(319,1563,foot,21,TEXT)
            self.tx(2335,1563,'m   /   H ABOVE GAME SEA   /   ISSUE 1    •    600 × 400 mm',19,SUB,'end',b=True,sp=1.3)
    def add(self,s):self.v.append(s)
    @contextmanager
    def group(self,key,attrs=''):
        self.i+=1;self.add(tokens(key+'-'+str(self.i),attrs))
        yield
        self.add('</g>')
    @contextmanager
    def clip(self,x,y,w,h):
        self.i+=1;name=f'box{self.i}'
        self.add(f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{name})">')
        yield
        self.add('</g>')
    def rect(self,x,y,w,h,f=NONE,c=NONE,l=1,a=1,dash=''):
        if w<0:x+=w;w=-w
        if h<0:y+=h;h=-h
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" {paint(f,c,l,a,dash)}/>')
    def line(self,x,y,X,Y,c=INK,l=1.5,dash='',a=1):
        self.add(f'<path d="M{x:.2f} {y:.2f}L{X:.2f} {Y:.2f}" {paint(NONE,c,l,a,dash)}/>')
    def path(self,s,f=NONE,c=INK,l=1.6,a=1,dash=''):
        self.add(f'<path d="{s}" {paint(f,c,l,a,dash)}/>')
    def poly(self,q,f=NONE,c=INK,l=1.4,a=1,dash=''):
        self.add(f'<polygon points="{pts(q)}" {paint(f,c,l,a,dash)}/>')
    def lines(self,q,c=INK,l=1.4,dash='',a=1):
        self.add(f'<polyline points="{pts(q)}" {paint(NONE,c,l,a,dash)}/>')
    def dot(self,x,y,r=3,f=INK,c=NONE,l=1,a=1):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" {paint(f,c,l,a)}/>')
    def tx(self,x,y,t,s=22,c=TEXT,an='start',f=SANS,b=False,sp=0,halo=0,bg=BONE,angle=0):
        t=str(t)
        if not angle:
            tw=width(t,s,f,b)+sp*len(t)
            left=x-tw*dict(start=0,middle=.5,end=1)[an]
            if left<0 or left+tw>2400 or y>1600:self.bad.append((t,left,left+tw,y))
        extras=(f' transform="rotate({angle} {x} {y})"'if angle else '')+(f' paint-order="stroke" stroke="{bg}" stroke-width="{halo}"' if halo else '')
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{an}" font-family="{f}" letter-spacing="{sp}"{extras}>{html.escape(t)}</text>')
    def p(self,x,y,t,w,s=22,c=SUB,lh=32,b=False):
        for paragraph in t.split('\n'):
            line=''
            for word in paragraph.split():
                candidate=(line+' '+word).strip()
                if line and width(candidate,s,SANS,b)>w:
                    self.tx(x,y,line,s,c,b=b);y+=lh;line=word
                else:line=candidate
            self.tx(x,y,line,s,c,b=b);y+=lh
        return y
    def title(self,x,y,t,s=33,c=INK):self.tx(x,y,t,s,c,f=SER)
    def sub(self,x,y,t,s=19,c=TEAL,an='start'):self.tx(x,y,t.upper(),s,c,an,b=True,sp=2.05)
    def tag(self,x,y,t,c=TEAL,s=18):
        w=max(41,width(t,s,MONO,True)+17)
        self.rect(x-w*.5,y-17,w,34,c,WHITE,1.35)
        self.tx(x,y+s*.34,t,s,WHITE,'middle',MONO,True)
    def leader(self,point,elbow,end,t,s=20,c=INK,an='start',bg=BONE):
        self.dot(*point,3.8,c,WHITE,1.3)
        self.lines([point,elbow,end],c,1.45)
        self.tx(end[0],end[1]-8,t,s,c,an,b=True,halo=5,bg=bg)
    def dim(self,x,X,y,origin,t,s=19,c=RUST,bg=BONE):
        for i,u in enumerate([x,X]):
            if origin is not None:
                y0=origin[i] if isinstance(origin,tuple) else origin
                self.line(u,y0,u,y+(5 if y>y0 else -5),c,1.05)
            self.line(u-5,y+5,u+5,y-5,c,2)
        self.line(x,y,X,y,c,1.45)
        self.tx((x+X)/2,y-8,t,s,c,'middle',b=True,halo=4,bg=bg)
    def vdim(self,x,y,Y,origin,t,s=19,c=RUST,bg=BONE):
        for i,v in enumerate([y,Y]):
            if origin is not None:
                x0=origin[i] if isinstance(origin,tuple) else origin
                self.line(x0,v,x+(5 if x>x0 else -5),v,c,1.05)
            self.line(x-5,v+5,x+5,v-5,c,2)
        self.line(x,y,x,Y,c,1.45)
        self.tx(x-9,(y+Y)/2,t,s,c,'middle',b=True,halo=4,bg=bg,angle=-90)
    def level(self,x,y,t,c=TEAL,side=1,s=19):
        self.poly([(x,y),(x-7,y-12),(x+7,y-12)],c)
        self.line(x-10,y,x+10,y,c,1.6)
        self.tx(x+side*15,y-4,t,s,c,('start'if side>0 else'end'),b=True,halo=4)
    def bar(self,x,y,mm,n=4,length=40,fg=INK,bg=BONE):
        w=mm*length/n
        for i in range(n):self.rect(x+i*w,y,w,9,fg if i%2==0 else bg,fg,1.2)
        for i in [0,1,n]:
            self.tx(x+i*w,y-9,f'{i*length/n:g}'+(' m'if i==n else ''),18,fg,'middle',b=True,halo=4,bg=bg)
    def arrow(self,p,q,c=TEAL,l=2,size=10):
        x,y=q;ang=math.atan2(y-p[1],x-p[0]);self.line(*p,*q,c,l)
        self.poly([q]+[(x-size*math.cos(ang+b),y-size*math.sin(ang+b))for b in [-.44,.44]],c,c,1)
    def save(self,name):
        title=f'{self.nn:02}-{name}'
        svg='\n'.join(self.v+['</svg>'])
        (BASE/(title+'.svg')).write_text(svg,encoding='utf8')
        proof=BASE/'proof';proof.mkdir(exist_ok=True)
        for path,w in [(BASE,3000),(proof,1500)]:
            png=resvg_py.svg_to_bytes(svg_string=svg,width=w,height=2*w//3,dpi=96)
            (path/(title+'.png')).write_bytes(png)
        print(title,'width audit',self.bad,flush=True)
