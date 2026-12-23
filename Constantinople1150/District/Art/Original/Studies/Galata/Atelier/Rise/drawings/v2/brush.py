"""Field pen for original measured SVG drawings. No raster textures."""
from context import *
import random,html,xml.etree.ElementTree as ET
from functools import lru_cache
import atmosphere as old
from pen import *
from cover import cottages,orch,paths,zone,base,band,A,B,sh,bezpoly
import resvg_py
from collections import defaultdict
ink=old.ink;leaf=old.leaf;mass=old.mass
PATCH=np.load(HERE/'BrushWeights.npz')
pos=PATCH['XYH'];ht=PATCH['top_agl'];kind=PATCH['type'];flow=PATCH['flow'];dry=PATCH['exposure']
R=Lens(389)
R.width=1280;R.height=720;R.f*=8/9
R.horizon=R.height*.5+R.f*R.s/R.c
black='#22241b'
@lru_cache(2048)
def tint(c,k):return hexmix(c,'#1f1c21',-k*.095)if k<0 else hexmix(c,'#ffde86',k*.091)
def blade_segments(d,strokes,w=.53):
    for c,parts in strokes.items():
        if parts:d.path(''.join(parts),NONE,c,w)
def put(d,strokes):
    for c,parts in strokes.items():
        if parts:d.path(''.join(parts),c,NONE)
def foliage(r):
    # Twenty-four pocket shapes for overlapping leaves. All drawing units relative to the plant.
    options=[]
    for i in range(12):
        f=[]
        for j in range(56):
            t=r.random()*6.283;a,b=cos(t),sin(t);k=r.random()**.48
            x,y=a*k,b*k;q=r.uniform(.065,.18)
            f.append(f'M{x:.2f} {y:.2f}q{q:.2f} {q*-.6:.2f} {q*1.75:.2f} {q:.2f}q{-q*1.32:.2f} {q*.81:.2f} {-q*1.75:.2f} {-q:.2f}')
        options.append(f'<path id="sp{i}" d="{"".join(f)}"/>')
    return ''.join(options)
class Page(old.Plate):
    def __init__(self,*args):
        super().__init__(*args)
        old.basic(self,'meadow',['#41582c','#6a713c','#626635','#433f24','#383321'])
        old.basic(self,'wheat',['#866734','#ab873b','#8e7237','#5e542d','#3d402a'])
        old.basic(self,'clay2',['#94794d','#ac794e','#a06b4a','#875039','#72442e'])
        old.basic(self,'tintsky',['#576c82','#97919a','#dca482','#ffd697'])
        old.basic(self,'tightbay',['#b99985','#928383','#64717a','#565d5f'])
        self.add('<defs>'+foliage(random.Random(261207))+'</defs>')
    def save(self,title,extract=None):
        name=f'{self.nn:02}-{title}'
        svg='\n'.join(self.v+['</svg>']).replace('B     /     WORKING HARBOUR','A + B     /     RIDGE ROAD').replace('Measured study   ·   Issue 1','Near hillside   ·   Issue 2').replace('ISSUE 1','ISSUE 2').replace('GOLDEN HORN','GALATA RISE').replace('<svg xmlns=','<svg xmlns:xlink="http://www.w3.org/1999/xlink" xmlns=')
        assert not self.bad,self.bad
        doc=ET.fromstring(svg)
        ids=[v.get('id') for v in doc.iter() if v.get('id')]
        assert len(set(ids))==len(ids)
        (HERE/(name+'.svg')).write_text(svg,encoding='utf8')
        proof=HERE/'proof';proof.mkdir(exist_ok=True)
        for path,w in [(proof,1500),(HERE,3600)]:
            png=resvg_py.svg_to_bytes(svg_string=svg,width=w,height=2*w//3,dpi=96)
            (path/(name+'.png')).write_bytes(png)
        if extract:
            view,x,y,w,h,W,H0=extract
            art=svg.replace('viewBox="0 0 2400 1600"',f'viewBox="{x} {y} {w} {h}"').replace('width="600mm" height="400mm"',f'width="{W}" height="{H0}"')
            (HERE/(view+'.png')).write_bytes(resvg_py.svg_to_bytes(svg_string=art,width=W,height=H0,dpi=96))
        print(name,len(svg),flush=True)
def foliage_use(d,x,y,w,h,c,n,angle=0,a=1):
    d.add(f'<use xlink:href="#sp{n%12}" transform="translate({x:.2f},{y:.2f}) rotate({angle:.1f}) scale({w:.2f},{h:.2f})" fill="{c}" opacity="{a:.2f}"/>')
def canopy(d,r,x,y,w,h,k=0,fruit=False):
    p=[['#1a241c','#2e3922','#52552a','#8e7f38'],['#242829','#3c442d','#5e6530','#948239'],['#252824','#373923','#776737','#bd913e']][k]
    d.dot(x,y,min(w,h)*.63,p[1])
    for i in range(25 if w>23 else 11):
        a=r.uniform(-.82,.82);b=r.uniform(-.86,.86)*(1-a*a)**.46
        u=x+w*a;v=y+h*b
        t=r.uniform(.18,.4)
        light=round(min(2,max(0,(a-b+.8)*.85)))
        leaf(d,u,v,w*t,h*t,p[light],i)
        if w>9:foliage_use(d,u+.09*w,v-.091*h,t*w*.85,t*h*.85,p[min(3,light+1)],i,12*a)
        if w>27:foliage_use(d,u,v+.035*h,t*w*.9,t*h*.82,p[light],i+2,10*a)
        if fruit and i%3==0:d.dot(u+t*w*.38,v,r.uniform(.45,1.4),'#c18845')
def low_ground(d,e):
    tight=e is T;r=random.Random(1000)
    X=np.linspace(0,e.width,210);q=e.ray(X)
    t=np.arange(3.5,352,.7)
    a=e.o[:2]+q[:,None,:]*t[None,:,None];z=H(a)
    u=e.draw(a,z)[:,:,1]
    edge=np.nanmin(u,axis=1)
    ink(d,[(-4,edge[0]),*zip(X,edge),(e.width+4,edge[-1]),(e.width+4,e.height+11),(-4,e.height+11)],'url(#meadow)')
    # Frayed contour sweeps support the same colours and distances as the plant layer.
    for j in range(71):
        v=r.uniform(0,1);x=r.uniform(0,e.width);y=np.interp(x,X,edge)+v*(e.height-np.interp(x,X,edge))
        w=r.uniform(32,381);h=r.uniform(1,18)
        c=r.choice(['#929040','#7d652b','#292f24','#453525','#262023','#b59556'])
        d.path(f'M{x-w} {y-h*.4}q{w*.6} {-h} {w*1.09} {-h*.46}t{w*.88} {h*.28}q{-w} {h*1.2} {-1.97*w} {h*.18}',c,NONE,a=r.uniform(.08,.38))
def road(d,e):
    if e is T:return
    r=random.Random(881)
    st=np.arange(e.n+3,e.n+123,.30);valid=e.reach(np.stack([route(t)[:2]for t in st]))>2
    st=st[valid]
    def edge(v,noise=0):
        return [e.draw(layout(s,v+r.uniform(-noise,noise)),route(s)[2]-2.30)for s in st]
    for a,w,col,alpha in [(0,2.24,'#47341e',.8),(0,2.03,'url(#clay2)',1.),(-1.75,.23,'#775239',.5),(1.85,.13,'#65422d',.38),(-.69,.28,'#c18e5f',.39),(.77,.25,'#e0945d',.38),(-.07,.19,'#775d42',.25)]:
        ink(d,edge(a-w,.065)+edge(a+w,.06)[::-1],col,alpha*.79 if w<1 else alpha)
    for i in range(52):
        off=r.uniform(-1.97,1.97);j=r.randrange(0,140)
        d.lines(edge(off,.031)[j:j+r.randint(5,64)],r.choice(['#75553c','#e6bd88','#563928']),r.uniform(.3,1.5),a=r.uniform(.26,.48))
    facets=defaultdict(list)
    for i in range(2250):
        s=e.n+r.uniform(5.1,27);t=r.uniform(-2,2)
        x,y=e.draw(layout(s,t),route(s)[2]-2.29)
        if not -10<x<e.width+10:continue
        w=min(9,abs(r.gauss(.016,.014))*e.f/(s-e.n))
        c=r.choice(['#c49368','#ab7851','#694132','#7f5037','#d9b680','#765036'])
        facets[c].append(f'M{x:.1f} {y:.1f}l{w*.21:.1f} {-w*.29:.1f} {w:.1f} {w*.11:.1f} {-w*.68:.1f} {w*.33:.1f}z')
        if w>3.2:facets['#4b332a'].append(f'M{x:.1f} {y:.1f}l{-w:.1f} {w*.28:.1f} {w*1.4:.1f} {.4*w:.1f}z')
    put(d,facets)
    for i in range(4):
        x=r.uniform(-50,e.width+100);y=r.uniform(425,680);w=r.uniform(22,68)
        d.path(f'M{x-w} {y}q{w} -9 {w*1.55} -3l{w*.14} 8q{-w*.88} 1 {-w*1.69} -5','#2b2523',NONE,a=.091)
def homes2(d,e):
    for q in cottages:
        p=np.array(q['wall']);w=np.array(q['roof']);g=np.array(q['ridge'])
        top=e.draw(g,q['ridge_H']);edge=e.draw(w,q['eave_H']);a=e.draw(p,q['eave_H']-.04);b=e.draw(p,np.array(q['wall_grade'])-.07)
        for i in sorted(range(4),key=lambda i:-e.reach((p[i]+p[(i+1)%4])*.5)):
            j=(i+1)%4
            light=['#b38a62','#d4a573','#93664b','#deb480'][i]
            ink(d,[a[i],a[j],b[j],b[i]],light)
            ink(d,[b[i],b[j],a[j]*.19+b[j]*.81,a[i]*.19+b[i]*.81],'#584235')
            for t in [.37,.68]:
                u=a[i]*t+a[j]*(1-t);v=b[i]*t+b[j]*(1-t)
                x,y=.69*u+.31*v;h=abs(v[1]-u[1])*.26;ww=norm(a[j]-a[i])*.11
                d.rect(x-ww*.5,y,ww,h,'#302323')
                d.rect(x-ww*.5,y+h,ww*1.1,max(.45,h*.076),'#efc18c')
                d.line(x+.27*ww,y,x+.27*ww,y+h,'#834024',max(.5,.19*ww))
            d.line(*a[i],*a[j],'#302825',max(.6,.03*norm(b[i]-a[i])))
            if i in (1,3):ink(d,[edge[i],edge[j],top[1 if i==1 else 0]],light)
        for i,j,first,last,c in [(0,1,0,1,'#9e4f2e'),(3,2,0,1,'#b9673c')]:
            q0=edge[i];q1=edge[j];t0=top[first];t1=top[last]
            if (q0[1]+q1[1])<(t0[1]+t1[1]):continue
            ink(d,[q0,q1,t1,t0],c)
            d.line(*q0,*q1,'#492b23',1.3)
            for v in np.arange(.01,1,.038):
                a0=q0+v*(q1-q0);b0=t0+v*(t1-t0);d.line(*a0,*b0,'#ee9455',.89,a=.73)
            for v in np.arange(.01,.99,.105):
                d.line(*(q0+v*(t0-q0)),*(q1+v*(t1-q1)),'#4a2a20',.67,a=.61)
        d.line(*top[0],*top[1],'#f3aa6b',1.6)
def orchard_trees(d,e,front):
    for i,t in enumerate(orch):
        if (t['id'] in ('O4','O5'))!=front:continue
        x,y=e.draw(xy(t),t['ground_H']);u,v=e.draw(xy(t),t['top_H'])
        w=t['radius']*e.f/e.reach(xy(t));h=y-v
        d.line(x,y,x-w*.1,v+h*.24,'#30221d',max(.8,.093*w))
        d.path(f'M{x} {y-.23*h}l{w*.41} {-h*.37}',NONE,'#463329',max(.56,.05*w))
        canopy(d,random.Random(404+i),x,v+h*.38,w,.37*h,0,True)
def grasses(d,e):
    r=random.Random(5687)
    # In projected order, cool mats and cast stems precede individual glints.
    proj=e.draw(pos[:,:2],pos[:,2]);top=e.draw(pos[:,:2],pos[:,2]+ht)
    z=e.reach(pos[:,:2]);w=e.f/np.maximum(z,3)
    x,y=proj.T
    keep=(z>2)&(x>-w*.8)&(x<e.width+w*.8)&(top[:,1]<e.height+12)&(y>e.height*.45)&(z<151)
    ids=np.where(keep)[0];ids=ids[np.argsort(-z[ids])]
    # A rough understory prevents the seed silhouettes from reading as individual cards.
    palette={'grass':('#213321','#425d27','#6e8830','#a1b146'),
      'straw':('#3e3b1d','#6f712d','#aba248','#eac177'),
      'thyme':('#193421','#34532a','#62803d','#97af58'),
      'clover':('#1c2319','#39612f','#608b3d','#a3ae53'),
      'worn':('#564328','#77522d','#ae8350','#d8b477'),
      'fern':('#16211b','#2c3d23','#4a6027','#758745'),
      'leaf':('#342621','#584129','#6a642b','#b19c49'),
      'edge':('#422f22','#74552f','#a58248','#c9aa78'),
      'scrub':('#11241a','#294024','#526a35','#98a34c')}
    gran=40
    stamp=defaultdict(list);stroke=defaultdict(list);thin=defaultdict(list);seed=defaultdict(list)
    def flush():
        put(d,stamp);blade_segments(d,stroke,.94);blade_segments(d,thin,.51);blade_segments(d,seed,1.25)
        stamp.clear();stroke.clear();thin.clear();seed.clear()
    olddepth=0
    big=e is T
    for i in ids:
        k=kind[i];X,Y=x[i],y[i];h=max(1,Y-top[i,1]);W=w[i]*r.uniform(.24,.54)
        layer=int(48/max(4,z[i])*11)
        if layer!=olddepth:flush();olddepth=layer
        a,b=pos[i,:2]
        shade=.52*sin(.32*a+.57*b)+.38*sin(1.13*a+.26*b)+.23*cos(.86*b-.15*a)
        dark=max(-6,min(1,round(-1.4+3.35*shade+r.uniform(-1.15,1.03))))
        c0,c1,c2,c3=[tint(c,dark) for c in palette[k]]
        lut=[c0,c1,c2,c3]
        stretch=W*r.uniform(.64,1.28)
        if k=='edge':W*=.38;stretch*=.21
        if k=='straw':
            if (sin(a*.14+b*.44)+cos(a*.29-b*.12)+.45*flow[i])<.82:
                c0,c1,c2,_=[tint(c,dark)for c in palette['grass']]
                lut=[c0,c1,c2,tint('#c6b166',dark)]
            h*=r.uniform(.54,1.0)
        if k=='grass':h*=r.uniform(.77,1.0)
        if k=='edge':h*=r.uniform(.53,1)
        if k!='edge':stamp[c0].append(f'M{X-stretch:.1f} {Y-1:.1f}q{W*.84:.1f} {-h*.32:.1f} {stretch+W*.66:.1f} 0l{-W:.1f} {max(.7,h*.105):.1f}z')
        wind=-.12+.36*sin(a*.57+.32*b)+.19*cos(a*.28-b*.82)
        count=8 if h<5 else (13 if h<10 else (26 if h<23 else (48 if h<49 else 76)))
        if k in ('thyme','clover','leaf','scrub','fern'):
            if h>4:
                for j in range(3):
                    u=X+r.uniform(-.52,.52)*W
                    foliage_use(d,u,Y-h*(.49+.09*j),W*r.uniform(.32,.64),h*r.uniform(.23,.36),lut[j],i+j,wind*33,.92)
            count=max(4,count//3)
        if k=='worn':
            if W>14:
                for j in range(3):
                    U=X+r.uniform(-.81,.81)*W;v=Y+r.uniform(-3,2);t=r.uniform(.8,4.1)
                    stamp['#b59c6a'].append(f'M{U:.1f} {v:.1f}l{t:.1f} {-t*.61:.1f} {t*1.4:.1f} {t*.36:.1f} {-t*1.2:.1f} {t*.39:.1f}z')
            continue
        for j in range(count):
            rr=r.uniform(-1,1);U=X+rr*W;v=Y+r.uniform(-.12,.15)*h
            g=h*r.uniform(.27,1.03)*(1-.44*abs(rr))
            if k=='straw' and j%13:g*=r.uniform(.24,.78)
            lean=g*(wind+r.uniform(-.5,.48)+.59*rr)
            c=lut[r.choices([0,1,2,3],weights=[2,3,3,1])[0]]
            if g>7:
                m=f'M{U:.1f} {v:.1f}q{lean*.14:.1f} {-g*.66:.1f} {lean:.1f} {-g:.1f}'
            else:m=f'M{U:.1f} {v:.1f}l{lean:.1f} {-g:.1f}'
            if j%4==0 and g>9:
                stamp[c].append(m+f'q{-lean*.61:.1f} {g*.42:.1f} {-lean+max(.66,g*.056):.1f} {g:.1f}z')
            else:(stroke if j%2 else thin)[c].append(m)
            if k=='straw' and j%13==0 and g>7 and i%3:
                phi=r.uniform(-.23,.15)
                q=f'M{U+lean:.1f} {v-g:.1f}l{g*phi:.1f} {-g*.16:.1f}'
                seed[c3].append(q)
                if g>15:
                    for m in range(4):
                        f=m*.25
                        thin[c3].append(f'M{U+lean+g*phi*f:.1f} {v-g*(1+.16*f):.1f}l{(-1)**m*min(2,g*.043):.1f} {-g*.06:.1f}')
            if k in ('clover','thyme','grass')and (i%8==0 or i%17==0)and j%4==0:
                seed[r.choice(['#f3dba4','#f8b54c','#b28691'])].append(f'M{U+lean:.1f} {v-g:.1f}l{max(1.2,g*.08):.1f} -.6')
    flush()
