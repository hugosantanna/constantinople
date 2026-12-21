"""Native 2D vector drafting primitives. A2 at 4 drawing units/mm."""
from Layout import *
from xml.sax.saxutils import escape
from collections import Counter
W,H=2376,1680
paper='#faf7ec'; ivory='#fffdf6'; ink='#163d37'; sea='#176860'; blue='#337578'; subtle='#576b5e'; gold='#b47b31'; rust='#a6492d'; sand='#e9d4ad'; stone='#afa38d'; pale='#e6e6d4'; faint='#c3cab4'; peat='#594d37'; grass='#95a16b'; oak='#748953'; oak2='#98a269'; horn='#73947d'; under='#b4ba79'; soil='#d1b483'
SANS='Arial, sans-serif'; SERIF='Georgia, serif'
def nums(ps):return ' '.join('%.2f,%.2f'%(x,y) for x,y in ps)
def style(fill='none',stroke='none',w=1,op=1,dash=None):
    return f'fill="{fill}" stroke="{stroke}" stroke-width="{w}" opacity="{op}"'+(' stroke-dasharray="'+str(dash)+'"' if dash else '')
class Board:
    def __init__(self,i,title,subtitle,key):
        self.i=i; self.names=[]
        self.data=['<?xml version="1.0" encoding="UTF-8"?>',f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="594mm" height="420mm" viewBox="0 0 {W} {H}" stroke-linejoin="round" stroke-linecap="round">',f'<title>{escape(title)}</title><desc>{escape(subtitle)}</desc>']
        self.group('Sheet and scale')
        self.rect(0,0,W,H,paper)
        self.line([(68,52),(2308,52)],ink,3)
        self.line([(68,52),(195,52)],rust,7)
        self.text(71,93,'CONSTANTINOPLE   /   1150      •      GALATA HEIGHTS',22,ink,'bold',track=3.0)
        self.text(2306,93,'WOODLAND    /    A       ·       '+key.upper(),21,sea,'bold','end',track=2)
        self.text(68,163,title,66,ink,'normal',font=SERIF)
        self.text(2306,157,subtitle,27,subtle,'normal','end',font=SERIF,italic=True)
        self.line([(68,190),(2308,190)],faint,1.4)
        self.line([(68,1593),(2308,1593)],ink,2)
        self.text(70,1642,'COPPICE A     /     01',22,rust,'bold',track=2)
        self.text(435,1642,'CAMPAIGN BANK     •     METRES     /     Z ABOVE GAME SEA     /     PRINT A2 AT 100%',19,subtle,'bold',track=1.1)
        self.text(2306,1643,'W 0'+str(i)+'    /    05',25,ink,'bold','end',track=1.9)
        self.stop()
    def raw(self,x):self.data.append(x)
    def group(self,name,add=''):
        self.raw(f'<g inkscape:groupmode="layer" inkscape:label="{escape(name)}" id="layer-{len(self.names)+1}" {add}>');self.names.append(name)
    def stop(self):self.raw('</g>')
    def rect(self,x,y,w,h,c,stroke='none',sw=1,op=1):
        self.raw(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" {style(c,stroke,sw,op)}/>')
    def circle(self,x,y,r,c='none',stroke='none',w=1,op=1):
        self.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" {style(c,stroke,w,op)}/>')
    def oval(self,x,y,rx,ry,c='none',stroke='none',w=1,op=1,angle=0):
        self.raw(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" transform="rotate({angle:.1f} {x:.2f} {y:.2f})" {style(c,stroke,w,op)}/>')
    def poly(self,ps,c='none',stroke='none',w=1,op=1,dash=None):
        self.raw(f'<polygon points="{nums(ps)}" {style(c,stroke,w,op,dash)}/>')
    def line(self,ps,c=ink,w=1,op=1,dash=None):
        self.raw(f'<polyline points="{nums(ps)}" {style("none",c,w,op,dash)}/>')
    def path(self,d,fill='none',stroke='none',w=1,op=1,dash=None):
        self.raw(f'<path d="{d}" {style(fill,stroke,w,op,dash)}/>')
    def text(self,x,y,tx,sz=25,c=ink,wt='normal',anchor='start',font=SANS,track=0,italic=False,halo=0,angle=0):
        attr=f'fill="{c}" font-family="{font}" font-weight="{wt}" font-size="{sz}" text-anchor="{anchor}" letter-spacing="{track}"'
        if italic:attr+=' font-style="italic"'
        if halo:attr+=f' stroke="{paper}" stroke-width="{halo}" paint-order="stroke"'
        if angle:attr+=f' transform="rotate({angle:.2f} {x:.2f} {y:.2f})"'
        self.raw(f'<text x="{x:.2f}" y="{y:.2f}" {attr}>{escape(str(tx))}</text>')
    def clip(self,name,x,y,w,h):
        self.raw(f'<defs><clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#{name})">')
    def head(self,x,y,title,scale='',xend=2303):
        self.text(x,y,title.upper(),23,sea,'bold',track=2.1)
        if scale:self.text(xend,y,scale,23,subtle,'bold','end',track=1)
    def lines(self,x,y,lines,sz=25,gap=34,c=ink):
        for i,tx in enumerate(lines):self.text(x,y+i*gap,tx,sz,c)
    def arrow(self,a,b,c=rust,w=2,sz=11,dash=None,dual=False):
        a=np.array(a);b=np.array(b);d=b-a;f=d/np.linalg.norm(d);r=np.array([-f[1],f[0]])
        self.line([a,b],c,w,dash=dash)
        self.poly([b,b-sz*f+sz*.41*r,b-sz*f-sz*.41*r],c)
        if dual:self.poly([a,a+sz*f+sz*.41*r,a+sz*f-sz*.41*r],c)
    def dim(self,a,b,label,c=rust,offset=-10,sz=23):
        v=np.array(b)-a;h=math.degrees(math.atan2(v[1],v[0]))
        if h>90 or h<-90:v=-v;a,b=b,a;h=math.degrees(math.atan2(v[1],v[0]))
        t=(np.array(a)+b)/2+offset*np.array([-v[1],v[0]])/np.linalg.norm(v)
        self.arrow(a,b,c,1.9,10,dual=True)
        self.text(*t,label,sz,c,'bold','middle',halo=6,angle=h)
    def scale(self,x,y,k,segments,unit,lab='',c=ink):
        d=k*unit
        self.text(x,y-15,'0',19,c,'bold','middle',halo=5)
        for j in range(segments):
            self.rect(x+j*d,y,d,10,c if j%2==0 else paper,c,1.2)
            self.text(x+(j+1)*d,y-15,f'{(j+1)*unit:g}'+(' m' if j==segments-1 else ''),19,c,'bold','middle',halo=5)
        if lab:self.text(x+d*segments+42,y+10,lab,20,c,'bold',halo=5)
    def save(self,name):
        (BASE/(str(self.i).zfill(2)+'-'+name+'.svg')).write_text('\n'.join(self.data+['</svg>']),encoding='utf-8')
def cloud(x,y,rx,ry,rng,n=45,wind=.12):
    r=rng.uniform(0,6);t=rng.uniform(0,6);ps=[]
    for i in range(n):
        a=i*math.tau/n;u=1+wind*(.54*math.sin(a*3+r)+.38*math.cos(a*7+t)+rng.uniform(-.62,.62))
        ps.append((x+rx*u*math.cos(a),y+ry*u*math.sin(a)))
    return ps
def canopy(b,pt,t,k,micro=False):
    x,y=pt(t['co']);p=pt(t['p']);r=t['r']*k
    trim=t['id'] in ['O008','H008']
    if trim:
        name=t['id']+'-'+str(len(b.names))
        cs=[pt(v) for v in [[185,-688.5],[248,-688.5],[248,-651],[185,-651]]]
        b.raw(f'<defs><clipPath id="{name}"><polygon points="{nums(cs)}"/></clipPath></defs><g clip-path="url(#{name})">')
    rng=random.Random(t['id']+str(seed));kind=t['kind'];cp=kind=='stool'
    c=rng.choice({'oak':['#7b915c','#829357','#617d4c','#8c9b66'], 'hornbeam':['#73957d','#799974','#6a907d','#739282'],'stool':['#c1bb7b','#a2ac63','#acb777']}[kind])
    ps=cloud(x,y,r*.955,r*.955,rng,25 if micro else 53,.09)
    b.poly([(a+r*.09,b0+r*.11) for a,b0 in ps],ink,op=.10)
    b.poly(ps,c,ink,.75 if micro else 1.1,.68 if micro else .53)
    if not micro:
        for i in range(5 if cp else 8):
            a=math.tau*i/(5 if cp else 8)+rng.uniform(-.28,.28)
            x0=x+r*.57*math.cos(a);y0=y+r*.57*math.sin(a)
            b.poly(cloud(x0,y0,r*.34,r*.29,rng,17),paper if i>=4 else ink,op=rng.uniform(.05,.16))
            if not cp:
                b.line([p,(x0,y0),(x+r*.85*math.cos(a+.16),y+r*.85*math.sin(a+.16))],ink,.91,.4)
    b.circle(*p,max(1.15,t['db']*k*.5),ink,ivory,1.1 if not micro else .3)
    if trim:b.stop()
def existing_marks(b,pt,k,rect,micro=False):
    x0,y0,x1,y1=rect
    for w in mature:
        x,y=pt(w['p'])
        if x<x0 or x>x1 or y<y0 or y>y1:continue
        r=5 if micro else 9;b.circle(x,y,r+3,paper,ink,1.4)
        b.line([(x-r,y),(x+r,y)],ink,2.4);b.line([(x,y-r),(x,y+r)],ink,2.4)
    for w in moves:
        x,y=pt(w['p']);r=5 if micro else 9
        b.circle(x,y,r+1,ivory,rust,1.5)
        b.line([(x-r*.65,y+r*.65),(x+r*.65,y-r*.65)],rust,2.2)
def plotwood(b,pt,k,rect,micro=False):
    x0,y0,x1,y1=rect
    for t in sorted(trees,key=lambda q:q['h']):
        x,y=pt(t['p']);r=t['r']*k
        if x+r<x0 or x-r>x1 or y+r<y0 or y-r>y1:continue
        canopy(b,pt,t,k,micro)
def background(b,pt,k,rect,opacity=.46):
    from Grove import outer
    x0,y0,x1,y1=rect
    b.raw(f'<g opacity="{opacity}">')
    for t in sorted(outer,key=lambda t:t['h']):
        x,y=pt(t['p']);r=t['r']*k
        if x+r<x0 or x-r>x1 or y+r<y0 or y-r>y1:continue
        if t['kind']=='fig':
            b.poly(cloud(x,y,r,r,random.Random(t['id']),23,.19),'#4c8460',ink,1.35,.96)
            b.circle(x,y,2.9,ink,ivory,.9)
        else:canopy(b,pt,t,k,True)
    b.stop()
def datapt(b,pt,coord,dx,dy,text,c=ink,sz=24):
    x,y=pt(coord);a=(x+dx,y+dy);b.line([(x,y),a,(a[0]+(12 if dx>0 else -12),a[1])],paper,5);b.line([(x,y),a,(a[0]+(12 if dx>0 else -12),a[1])],c,1.6)
    b.circle(x,y,5,c,paper,1.7);b.text(a[0]+(18 if dx>0 else -18),a[1]+sz*.3,text,sz,c,'bold','start' if dx>0 else 'end',halo=7)
def planlane(b,pt,k,a=0,junction=False):
    t=along((a,end));pa=np.array([pt(q) for q in t])
    pp=np.array([pt(q) for q in pax])
    for w,c in [(4.18,peat),(4.0,'#f1e6c8'),(3.0,'#d6b783')]:
        b.line(pa,c,w*k)
        b.line(pp,c,(4.0 if w==3 else w)*k)
    b.line(pa,rust,max(1.85,k*.087),.97,'10 7' if k>5 else '7 4')
    b.line(pp,sea,2,1,'8 6')
    if junction:
        box=[pt([a,b0]) for a,b0 in [(215,-657),(215,-688.5),(219,-688.5),(219,-657)]]
        b.poly(box,'#fffdf1',sea,2.1,.52,'8 5')
        b.line([pt(w) for w in axis[::50]],sea,2.5)
        for i in [0,1,2]:
            q=pt(pack(i*.35+.18));d=pt(pack(i*.35+.24));b.arrow(q,d,sea,1.5,11)
def seatble(b,st,x0,x1,y,span,labels):
    for j in range(len(labels)):b.text(x0+(x1-x0)*j/(len(labels)-1),y,labels[j],21,subtle,'bold','middle')
def spec_rows(b,x,y,width,lines,cols,dy=38,sz=23):
    for i,row in enumerate(lines):
        if i>0:b.line([(x,y+dy*i-dy*.72),(x+width,y+dy*i-dy*.72)],faint,.95)
        for j,(p,tx) in enumerate(zip(cols,row)):
            b.text(x+p*width,y+dy*i,tx,sz if i else sz-3,ink if i else sea,'bold' if j==0 or i==0 else 'normal','start' if j==0 else 'end',track=.25 if i else .85)
