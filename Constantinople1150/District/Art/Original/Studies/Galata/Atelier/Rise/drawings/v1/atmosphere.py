"""Two-dimensional atmospheric ink studies. All coordinates in the plates are drawing units."""
from siteplan import *
sys.path.insert(0,str(D))
from pen import *
import random
from collections import defaultdict
import xml.etree.ElementTree as ET
from functools import lru_cache
skyline=read(OUT/'Banks.json')
observed=data(OUT/'Existing.csv')
oak=read(OUT/'Oaks.json')
terraces=read(OUT/'RoofSight.json')
join=read(V2/'Overlay.json')
barrier=read(P/'Site/Barrier.json')
lamps=data(Z/'Lamps.csv')
Y_SUN=153.54119835
ALT=5.38824337
SUN=vec(Y_SUN)
def gradient(d,name,stops,way='0 1'):
    x,y=way.split()
    d.add(f'<defs><linearGradient id="{name}" x1="0" y1="0" x2="{x}" y2="{y}">'+''.join(f'<stop offset="{k}" stop-color="{col}" stop-opacity="{opacity}"/>'for k,col,opacity in stops)+'</linearGradient></defs>')
def basic(d,name,colors,way='0 1'):
    gradient(d,name,[(i/(len(colors)-1),c,1)for i,c in enumerate(colors)],way)
class Plate(Sheet):
    def __init__(self,*args):
        super().__init__(*args)
        basic(self,'afterglow',['#445975','#97838c','#d59376','#ffd491','#ec9d63'])
        gradient(self,'raking',[(0,'#fddd93',0),(.5,'#ffbf75',.06),(1,'#ffca85',.55)],'1 0')
        basic(self,'field',['#70673a','#857439','#786130','#594b29','#282622'])
        basic(self,'track',['#926546','#cea269','#b98453','#72513e'])
        basic(self,'pool',['#a6847f','#74818b','#405b6e','#273c4a'])
        gradient(self,'mist',[(0,'#ffe0c6',0),(.36,'#ffe2bf',.13),(.58,'#ecbc98',.28),(1,'#fbdebd',0)])
        for i in range(7):
            b=random.Random(2026+i)
            paths=[]
            for j in range(80):
                a=b.uniform(-math.pi,math.pi);r=math.sqrt(b.random())
                x,y=r*math.sin(a),r*math.cos(a)
                paths.append(f'M{x:.2f} {y:.2f}l-.21 -.22 .2 .02 .1 -.13 .18 .29 -.07 .13 -.23 .01Z')
            d=''.join(paths)
            self.add(f'<defs><path id="leaf{i}" d="{d}"/></defs>')
    def save(self,name):
        title=f'{self.nn:02}-{name}'
        svg='\n'.join(self.v+['</svg>']).replace('B     /     WORKING HARBOUR','A + B     /     RIDGE ROAD').replace('GOLDEN HORN','GALATA RISE').replace('<svg xmlns=', '<svg xmlns:xlink="http://www.w3.org/1999/xlink" xmlns=')
        assert not self.bad,self.bad
        doc=ET.fromstring(svg)
        ids=[v.get('id') for v in doc.iter() if v.get('id')]
        assert len(set(ids))==len(ids)
        (OUT/(title+'.svg')).write_text(svg,encoding='utf8')
        proof=OUT/'proof';proof.mkdir(exist_ok=True)
        for path,w in [(proof,1500),(OUT,3600)]:
            png=resvg_py.svg_to_bytes(svg_string=svg,width=w,height=2*w//3,dpi=96)
            (path/(title+'.png')).write_bytes(png)
        print(title,len(svg),flush=True)
def ink(d,points,c,a=1):d.poly(points,c,NONE,0,a)
def leaf(d,x,y,w,h,col,i=0,a=1,ang=0):
    d.add(f'<use xlink:href="#leaf{i%7}" transform="translate({x:.2f},{y:.2f}) rotate({ang:.1f}) scale({w:.2f},{h:.2f})" fill="{col}" opacity="{a:.2f}"/>')
def mass(d,r,x,y,w,h,shade,mid,lit,n=9):
    leaf(d,x,y,w*.8,h*.86,shade,int(w*10))
    for i in range(n):
        a=r.uniform(0,6.28);u=r.uniform(.34,.91)*cos(a);v=r.uniform(.25,.79)*sin(a)
        k=r.uniform(.18,.46)
        if u-v>.32:leaf(d,x+w*u+w*.075,y+h*v-h*.08,w*k,.75*h*k,lit,i)
        leaf(d,x+w*u,y+h*v,w*k,h*k,mid if u-v>-.05 else shade,i)
def strokes(d,r,items,weight=.7):
    for (color,a),lines in items.items():
        p=''.join(f'M{x:.1f} {y:.1f}l{w:.1f} {v:.1f}' for x,y,w,v in lines)
        d.path(p,NONE,color,weight,a)
def sky(d,e):
    d.rect(0,0,1440,256,'url(#afterglow)')
    r=random.Random(7789)
    for i in range(42):
        left=r.uniform(-55,103);y=r.uniform(3.4,15.2);length=r.uniform(6,24)
        h=r.uniform(.3,3.5)*(y/15)**.65
        line=[];shade=[]
        for j in range(36):
            t=j/35;ang=left+t*length
            if abs(ang-e.yaw)>52:continue
            z=h*(.4+.5*cos(5*t)+.17*cos(24*t)+r.uniform(0,.18))*sin(math.pi*t)
            x=720+F*tan(radians(ang-e.yaw));a=y+z*.75+.27*sin(15*t)
            line.append(e.strip(x,288-F*tan(radians(a))/cos(radians(ang-e.yaw))))
            shade.append(e.strip(x,288-F*tan(radians(y-z*.23-h*.3*r.random()))/cos(radians(ang-e.yaw))))
        if len(line)>2:
            ink(d,line+shade[::-1],r.choice(['#6d596c','#88737b','#d3907a','#bc8378']),r.uniform(.12,.46))
            d.lines(shade,'#ffdd9b',r.uniform(.3,1.3),a=.25)
    d.rect(0,0,1440,253,'url(#raking)')
    for i in range(2):
        q=[]
        for x in range(0,1442,4):
            a=e.yaw+degrees(math.atan((x-720)/F))
            q.append((x,SKY-4-i*3+5*sin(a*.19)+4*cos(a*.44)+2*sin(a*.96+i)+r.uniform(-1,1)))
        ink(d,q+[(1440,249),(0,249)],['#97818b','#a17e82'][i],.42)
    for i in range(11):
        x,y=r.uniform(615,793)+(36-e.yaw)*15,r.uniform(117,156);w=r.uniform(1.3,4.2)
        d.path(f'M{x-w} {y-1}q{w*.8} -.7 {w} 1 q{w*.7} -1.8 {w*1.2} -1',NONE,'#493c42',.8,.81)
def ripple(d,e,b):
    r=random.Random(7458)
    d.rect(0,SKY+3,1440,141,'url(#pool)')
    items=defaultdict(list)
    for i in range(2400):
        a=r.uniform(-13,106);x=720+F*tan(radians(a-e.yaw));y=r.uniform(SKY+24,SKY+150)
        if x<-30 or x>1444:continue
        w=(y-SKY)*r.uniform(.01,.22)
        items[r.choice(['#efc895','#fcd393','#fc9462','#374557','#d3ada1']),.54 if a>53 else .33].append((x,y,w,r.uniform(-.45,.45)))
    strokes(d,r,items,.76)
def traced(e):
    line=[]
    for r in data(S/f'Route{e.n}.csv'):
        if float(r['metres'])<720 or r['model'].startswith(('Lateen','Distant','Sykai','Prospect')):continue
        x=float(r['column'])+.5;th=float(r['angle_deg'])-e.yaw
        y=288-F*tan(radians(float(r['top_deg'])))/cos(radians(th))
        if math.isfinite(y):line.append(e.strip(x,y))
    return np.array(line)
# shadow, lime, tile, ridge. These are drawing colours under late sun.
PALETTE=[
 ['#4b3941','#c89467','#98503d','#efb067'],
 ['#594043','#dcac77','#a46246','#ebac64'],
 ['#3d3947','#b88c6c','#6e4744','#c18257'],
 ['#5f4140','#e2b878','#b05b38','#ffc678'],
 ['#493c42','#d8a679','#824636','#ee965e']]
def city(d,e,b):
    rng=random.Random(859)
    y_top=traced(e)
    X=np.arange(0,1441,1)
    yt=np.interp(X,*y_top.T)
    ys=np.interp(X,b[:,0],np.where((b[:,5]>2242)|(b[:,5]-b[:,4]<150),SKY+4,b[:,1]))
    mask=np.where(ys>SKY+7)[0]
    if len(mask) and mask[0]>30:
        u=mask[0]-22;idx=np.arange(u,min(u+27,1441));t=(idx-u)/27
        ys[idx]=(1-t)*(SKY+4)+t*ys[min(1440,u+27)]
    yt=np.minimum(yt,ys)
    front=np.stack((X,ys),axis=1).tolist()
    vals=np.stack((X,yt),axis=1).tolist()
    ink(d,vals+front[::-1],'#785760')
    d.lines(vals,'#e2ae7e',.7)
    for i in range(2):
        p=[]
        for x in range(0,1441,2):
            z=(ys[x]-yt[x])*(.32+i*.32+.09*sin(x/81)+.03*sin(x/6))
            p.append((x,yt[x]+z+rng.uniform(-1,1)))
        ink(d,p+front[::-1],['#684a50','#443943'][i],.76)
    roles=sorted([q for q in terraces if e.n in q['views']],key=lambda q:-e.reach(q['xy']))
    for j,r in enumerate(roles):
        x,y=e.draw(r['xy'],r['h_ridge'])
        if not -15<x<1455:continue
        q=int(min(1440,max(x,0)))
        z=e.reach(r['xy']);w,x1=np.ptp([e.draw(a,r['h_eaves'])[0]for a in r['eaves']]),x
        y=max(yt[q],y);bottom=min(ys[q],e.draw(r['xy'],r['h_foot'])[1])
        if y>=bottom:continue
        h=max(.45,min(bottom-y,(r['h_ridge']-r['h_eaves'])*F/z))
        x0=x-w*.5;x1=x+w*.5
        l=min(1,max(.0,(z-800)/1850))
        shadow,wall,tile,crest=[hexmix(c,'#b79b9b',l*.64)for c in PALETTE[r['family_code']]]
        axis=r['ridge_xy']
        a,bb=sorted(e.draw(v,r['h_ridge'])[0]for v in [axis[0],axis[-1]])
        a=min(x,max(x0,a));bb=max(x,min(x1,bb))
        d.rect(x0,y+h,w,bottom-y-h,shadow)
        lit=r['family_code'] not in (2,4) or r['detail']
        if lit:d.rect(x+w*.04,y+h+.46,w*.46,max(0,bottom-y-h-.46),wall)
        ink(d,[(x0,y+h),(a,y),(bb,y),(x1,y+h)],tile)
        if lit:ink(d,[(bb,y),(x+.07*w,y+h),(x1,y+h)],crest)
        d.line(a,y,bb+.28,y,crest,.53)
        if r['detail']:
            d.line(x0,y+h+.1,x1,y+h+.1,shadow,.81)
            if bottom-y-h>2:d.rect(x+w*.21,y+h+1,.73,1.05,shadow)
    for g in data(Z/'Groves.csv'):
        d0=e.reach(xy(g))
        if d0<280:continue
        x,y=e.draw(xy(g),float(g['h_ground']))
        if x<0 or x>1440:continue
        h=float(g['height_limit'])*F/d0
        for j in [-.28,0,.34]:
            t=h*rng.uniform(.6,1)
            if y-t<yt[int(x)]:continue
            leaf(d,x+j*h,y-.49*t,.15*t,.44*t,'#3c4644',int(t))
    for k in ['02','03','04','06','07']:
        m=M[k];z=e.reach(m[:2])
        if z<1:continue
        x,y=e.point(m);r=F/z
        if not -45<x<1485:continue
        if k in ('02','03'):
            # Cross, lead shell, tympanum and shoulder differ between the two monuments.
            a=float(17.1 if k=='03' else 9.7)*r
            top=e.draw(m[:2],90.80 if k=='03' else m[2]-2.)[1]
            side=top+.69*a
            cap='#55474f' if k=='03'else '#584c54'
            h1=side+a*.6
            d.rect(x-a*1.8,h1,3.6*a,.62*a,'#84493a')
            d.rect(x-a*1.22,side,a*2.44,a,'#a75840')
            d.rect(x,side,1.15*a,a,'#de9056')
            for i in range(7):d.rect(x+a*(i/3.5-.91),side+.17*a,.115*a,.39*a,'#493847')
            for t in [-1,1]:
                d.rect(x+t*1.6*a-.18*a,side+.37*a,.36*a,.9*a,'#b76945')
                d.line(x+t*1.6*a-.18*a,side+.37*a,x+t*1.6*a+.18*a,side+.37*a,'#ffcf78',.76)
            d.path(f'M{x-a} {side} Q{x-a*.8} {top} {x} {top} Q{x+a*.8} {top} {x+a} {side}Z',cap,NONE)
            d.path(f'M{x-.18*a} {top} Q{x+a*.76} {top-.06*a} {x+a} {side}',NONE,'#ffe093',.92)
            d.line(x,y,x,top+.3,'#543539',.83);d.line(x-1.25,y+1,x+1.25,y+1,'#543539',.74)
            d.line(x-a,side,x+a,side,'#fad78d',.65)
        else:
            d.rect(x-r*1.6,y+r*2,3*r,21*r,'#58444a')
            d.rect(x+r*.25,y+r*2,r*.68,21*r,'#fbd28e')
            d.dot(x,y+r,2.2*r,'#513d46')
def planting(d,e,proposal=True):
    for i,f in enumerate(['LockedSight.csv','FarTrees.csv'] if proposal else ['LockedSight.csv']):
        with d.group('new-crowns' if i else 'locked-crowns'):
            rows=data(OUT/f)
            for a in sorted(rows,key=lambda g:-e.reach(xy(g))):
                h=float(a[f'eye_{e.n}'])
                if h<.85:continue
                z=e.reach(xy(a))
                if z<400:continue
                X,Y=e.draw(xy(a),float(a['top_H']))
                w=F*float(a['radius'])/z
                fill='#273633' if i else '#45443d'
                lit='#7b7e44' if i else '#776c49'
                if a['type'].endswith('cypress'):
                    ink(d,[(X-w*.8,Y+h),(X-w,Y+h*.64),(X-.5*w,Y+.24*h),(X,Y),(X+.8*w,Y+.48*h),(X+w,Y+h)],fill)
                    d.line(X,Y,X+.8*w,Y+h*.72,lit,w*.24)
                else:
                    leaf(d,X,Y+h*.53,w*.86,h*.4,fill,int(X))
                    leaf(d,X+.41*w,Y+h*.31,w*.53,h*.22,lit,int(X)+3)
                    leaf(d,X-.21*w,Y+h*.60,w*.7,h*.32,fill,int(X)+5)
def wall(d,e):
    for k in ('West','East'):
        rows=[q for q in data(Z/'Curtain.csv') if q['run']==k]
        for p,q in zip(rows,rows[1:]):
            if min(e.reach(xy(p)),e.reach(xy(q)))<=10:continue
            a,b=e.draw(xy(p),float(p['crown'])),e.draw(xy(q),float(q['crown']))
            a0,b0=e.draw(xy(p),0),e.draw(xy(q),0)
            if min(a[0],b[0])>1450 or max(a[0],b[0])<-5:continue
            ink(d,[a,b,b0,a0],'#855649' if int(float(q['station']))%7<3 else '#a56748')
            d.line(*a,*b,'#ffd38d',.95)
            d.line(*a0,*b0,'#453941',1.22)
    for q in join['retained']['old_returns']:
        a,b=q['start'],q['outer']
        ink(d,[e.draw(a,q['h_body']),e.draw(b,q['h_body']),e.draw(b,0),e.draw(a,0)],'#875749')
        d.line(*e.draw(a,q['h_merlon']),*e.draw(b,q['h_merlon']),'#ffcd82',.88)
    with d.group('pending-links'):
        for t in join['ties']:
            rows=t['sections']
            for a,b in zip(rows,rows[1:]):
                top=a['forward_H']
                u,v=e.draw(xy(a),top),e.draw(xy(b),top)
                ink(d,[u,v,e.draw(xy(b),0),e.draw(xy(a),0)],'#956044')
                d.line(*u,*v,'#efb675',.66)
    for a in data(Z/'Towers.csv')+[dict(id='K',x=M['K'][0],y=M['K'][1],crown=17.15,span=15.)]:
        z=e.reach(xy(a))
        if z<30:continue
        x,y=e.draw(xy(a),float(a['crown']));w=F*float(a['span'])/z
        if x<-20 or x>1460:continue
        h=e.draw(xy(a),0)[1]-y
        d.rect(x-w*.67,y,1.34*w,h,'#644245')
        d.rect(x-w*.1,y,.6*w,h,'#d39059')
        for i in [-.37,0,.37]:d.rect(x+i*w-.13*w,y-1,.26*w,1.32,'#f9cc84')
        d.rect(x-w*.45,y+.29*h,w*.21,h*.16,'#342932')
    for a in lamps[:13]:
        if e.reach(xy(a))<10:continue
        x,y=e.draw(xy(a),float(a['h']))
        if 0<x<1440:
            d.dot(x,y,4.25,'url(#wick)');d.dot(x,y,.91,'#fff2ac')
    # Low-contrast fog ribbon, never a hard white waterline.
    d.rect(0,SKY+12,1440,56,'url(#mist)')
    d.rect(0,SKY-3,1440,55,'url(#mist)',a=.5)
def ships(d,e):
    for a in observed:
        if a['name']!='Lateen':continue
        z=e.reach(xy(a))
        if z<65 or z>1680:continue
        b=np.asarray(skyline[str(e.n)])
        px,py=e.draw(xy(a),0)
        if z>np.interp(px,b[:,0],b[:,5]):continue
        x,y=e.draw(xy(a),0);h=F*float(a['H1'])/z
        if not -40<x<1480 or y>415:continue
        u=float(a['yaw']);q=1 if sin(radians(u-e.yaw))>0 else -1
        w=F*float(a['width'])/z
        d.line(x,y,x,y-h,'#55403b',.86)
        ink(d,[(x-.51*w,y-.13*h),(x+.49*w,y-.17*h),(x+.34*w,y),(x-.33*w,y)],'#372c32')
        ink(d,[(x-.48*w*q,y-.21*h),(x+.07*w*q,y-h),(x+.32*w*q,y-.34*h)],'#cf9864')
        ink(d,[(x-.13*w*q,y-.29*h),(x+.07*w*q,y-h),(x+.28*w*q,y-.34*h)],'#ffdc96')
        d.line(x-.51*w*q,y-.19*h,x+.105*w*q,y-h*1.035,'#4b3631',.69)
        d.line(x-.29*w*q,y+.4,x-w*q,y+1.4,'#ffd997',.81)
        for i in range(4):
            d.line(x-w*.31+i%2*1.5,y+2+i*2,x+w*.25-i*.4,y+2+i*2,'#e1a365',.86,a=.47-i*.085)
    # The original reach, represented by its straight sightline only.
    a,b=barrier['Start'],barrier['Far']
    if min(e.reach(a[:2]),e.reach(b[:2]))>10:
        p,q=e.draw(a[:2],.6),e.draw(b[:2],.6)
        d.line(*p,*q,'#332e32',1.04,'1 1')
def fort(d,e):
    a=read(S/f'Route{e.n}.json')['landmark_pixels'].get('Kastellion')
    if not a:return
    x,y=e.strip(a['xmin'],a['top']);X,Y=e.strip(a['xmax'],a['bottom'])
    w=X-x;h=Y-y
    def turret(u,v,s,b):
        l=x+u*w;t=y+h*v;z=s*w;f=y+h*b
        d.rect(l,t,z,f-t,'#6c3e37')
        d.rect(l+.25*z,t,.75*z,f-t,'#b26b44')
        d.rect(l+.76*z,t,.24*z,f-t,'#eaa764')
        for j in range(max(3,int(z/4))):
            xx=l+z*j/max(3,int(z/4))
            d.rect(xx,t-h*.058,z/max(3,int(z/4))*.68,h*.062,'#e7a461')
            d.line(xx,t-h*.058,xx+z/max(3,int(z/4))*.68,t-h*.058,'#ffdb9c',.66)
        for k in [.2,.39,.72]:
            d.rect(l,t+(f-t)*k,z,h*.029,'#6e433e');d.rect(l,t+(f-t)*k,z,.66,'#ffd697')
        for k in [.33,.55,.74]:d.rect(l+k*z,t+(f-t)*.26,max(.71,.029*z),.083*(f-t),'#402e35')
    turret(.1,.065,.32,.93)
    turret(.25,.43,.72,.95)
    turret(.46,.34,.24,.87)
    turret(.77,.43,.22,1)
    turret(.01,.58,.18,.95)
    d.path(f'M{x+w*.51} {Y}v{-h*.17}q{w*.043} {-h*.13} {w*.085} 0V{Y}Z','#392833',NONE)
