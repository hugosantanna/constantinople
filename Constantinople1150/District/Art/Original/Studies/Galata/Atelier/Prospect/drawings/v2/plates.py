"""Vector overlay on the supplied first issue. Uses its drawing pen without its save method."""
import sys
from pathlib import Path
import join as J
sys.path.insert(0,str(J.PRIOR))
from approach import canopy
from profile import Strip
from folio import *
import xml.etree.ElementTree as ET
from PIL import Image

OUT=J.OUT
TIES=read(OUT/'Overlay.json')['ties']
TRACE=read(OUT/'KentenarionTrace.json')
EXACT=read(OUT/'Audit.json')
BANK=read(OUT/'Bake.json')['substrate']
SECTIONS=J.scan(OUT/'Profile.csv',['run'])
STONE='#c4ad89';TIERRA='#b06945';TIE='#a94a2b';NECK='#d49a6c';DARKINK='#44342a'
class Rev(Sheet):
    def save(self,name):
        title=f'{self.nn:02}-{name}'
        svg='\n'.join(self.v+['</svg>']).replace('Measured study   ·   Issue 1','Tie-in study   ·   Issue 2').replace('ISSUE 1','ISSUE 2')
        root=ET.fromstring(svg)
        ids=[z.attrib['id']for z in root.iter()if 'id'in z.attrib]
        assert len(set(ids))==len(ids) and not self.bad,str(self.bad)
        (OUT/(title+'.svg')).write_text(svg,encoding='utf8')
        proof=OUT/'proof';proof.mkdir(exist_ok=True)
        for path,w in [(OUT,3000),(proof,1500)]:
            png=resvg_py.svg_to_bytes(svg_string=svg,width=w,height=2*w//3,dpi=96)
            target=path/(title+'.png')
            target.write_bytes(png)
            im=Image.open(target)
            assert im.size==(w,2*w//3);im.verify()
        print(title,'SVG and PNG verified',flush=True)
def projected(d,g,show=False):
    # All measurements are from the dry face. Use a water datum as in sheet 03.
    e=EYES[g.name]
    p=lambda a,h:g.pos([*a,h])
    def course(x,y,z,c,w):
        d.line(*p(x,z),*p(y,z),c,w)
    def strip(x,y,h,t,c=STONE,w=.48):
        q=[p(x,h),p(y,h),p(y,t),p(x,t)]
        d.poly(q,c,LINE,w)
    with d.clip(g.x,g.y,g.w,g.h):
        for q in TIES:
            for j,r in enumerate(q['sections'][:-1]):
                x=J.rowxy(r);y=J.rowxy(q['sections'][j+1])
                strip(x,y,0,r['forward_H'],NECK if show else '#bf9e79',.34)
                for h in [.93,3.81,6.91]:course(x,y,h,'#8d5339',.78)
                course(x,y,r['forward_H'],TIE if show else '#e8c787',1.7 if show else 1.05)
        for q in J.returns():
            x,y=q['start'],q['outer']
            strip(x,y,0,q['h_body'],STONE)
            for h in [.93,3.81,6.91]:course(x,y,h,'#975D44',.83)
        ref=TRACE[g.name]['upper']
        crest=[(g.px(a),g.py(ph))for a,ph in ref]
        # Lower edge follows original return ends and first watch masonry.
        start=[r['outer'] for r in J.returns() if r['side']==-1 and r['j']==2][0]
        finish=[r['outer']for r in J.returns() if r['side']==1 and r['j']==2][0]
        fill=crest+[p(finish,0),p(J.O,0),p(start,0)]
        d.poly(fill,'#c7b18e',LINE,.52)
        t=J.wxy([.0015,-6.0565]);u=J.wxy([.0015,6.0565])
        strip(t,u,0,15.611,'#d3ba92')
        v=J.wxy([12.0225,-6.0565])
        if p(v,0)[0]<p(t,0)[0]:strip(v,t,0,15.611,'#957257')
        for q in J.returns():
            x,y=q['start'],q['outer']
            for h in [.93,3.81,6.91]:course(x,y,h,'#88513a',.72 if not show else 1.38)
        for h in [11.79,12.05,15.06]:course(t,u,h,'#9e5e46',.69 if not show else 1.25)
        for i in (-1,0,1):
            lo=J.wxy([0,i*3.36-.49]);hi=J.wxy([0,i*3.36+.49])
            strip(lo,hi,12.65,14.14,DARKINK,.16)
        d.lines(crest,LINE,1.15)
        # Chain exists separately. Only a fine witness to the line of the fixed bays.
        a=J.O-24*J.vec(J.A)
        d.line(*p(a,1.08),*p(J.O,1.08),DARKINK,1.2)
        for i in [1,2]:
            x,y=p(J.O-8.26*i*J.vec(J.A),.32)
            d.line(x-2,y,x+2,y,DARKINK,1.75)
def notch(d,g,name):
    e=EYES[g.name]
    s=EXACT['sightlines'][g.name]['intervals_deg']
    for j,k in enumerate(['K-E','K-W']):
        x=g.px(np.mean(s[k]));y=g.y+g.h
        y0=g.pos([*TIES[1-j]['face_centres'][0],0])[1]
        d.lines([(x,y0+3),(x,y-52),(x+(12 if j else -12),y-44)],WHITE,1.2)
        d.tx(x+(13 if j else -13),y-20,k,19,WHITE,'middle',MONO,True,halo=3,bg=DEEP)
    if name=='Jetty':
        x=g.px(40.65694);y=g.py(3.36083)
        d.leader((x,y-4),(x+25,y-47),(x+66,y-47),'Hagia Sophia',18,INK,bg='#ccdedf')
def closeup(d):
    X=1674;Y=682;W=655;H=226
    g=Strip(d,'SurveyReveal',X,Y,W,H,27.2,34.3,Y-108)
    with d.clip(X,Y,W,H):
        d.rect(X,Y,W,H,'#eee8d5')
        d.rect(X,Y+108,W,130,'#b6d4d0')
        for a,b in [(27.2,27.81),(33.72,34.3)]:
            d.rect(g.px(a)-1,Y+65,g.px(b)-g.px(a)+2,44,'#b8a383',LINE)
        projected(d,g,True)
        for yaw,label in [(28.06,'K-E'),(33.40,'K-W')]:
            x=g.px(yaw);d.tag(x,Y+168,label,TIE,18);d.line(x,Y+147,x,Y+102,TIE,1.25)
        x=g.px(30.7)
        d.tx(x,Y+197,'Original tower and returns',20,INK,'middle',b=True)
    d.rect(X,Y,W,H,NONE,INK,1.1)
def witness():
    d=Rev(8,'At the chain anchorage','Two lengths of curtain complete the line left of the domes. The tower, its six wall returns and the entire barrier remain in place.','First opening  /  addendum','Same eyes, sky and slopes as sheet 03   ·   K-E faces the headland   ·   K-W faces the market quays')
    for i,(name,title,desc,a,b,zero) in enumerate([('SurveyReveal','01    The reserved interval','Sheet 03    /    26°–63°    /    H 53.43',26,63,138),
                    ('SurveyReveal','02    The same opening with the wall joined','Rider    /    26°–63°    /    H 53.43',26,63,138),
                    ('Jetty','03    From the last boards','Pier    /    9°–68°    /    H 2.94',9,68,192)]):
        Y=280+i*412
        d.title(66,Y-22,title,31)
        d.tx(1606,Y-23,desc,20,TEAL,'end',b=True)
        g=Strip(d,name,68,Y,1538,334,a,b,Y+zero)
        # At this wider pier field, every original V1 link projects to <=100 units.
        g.draw()
        if i:projected(d,g)
        if i<2:
            canopy(d,68,Y,1538,334)
            x=g.px(43.03147);y=g.py(1.13349)
            d.leader((x,y-5),(x+28,Y+52),(x+71,Y+52),'Hagia Sophia',18,INK,bg='#ccdedf')
        if i==0:
            x=g.px(27.81);x1=g.px(33.72)
            d.dim(x,x1,Y+299,(Y+246,Y+246),'141 m reserve',17,WHITE,DEEP)
        else:notch(d,g,name)
        d.rect(68,Y,1538,334,NONE,INK,1.2)
    d.line(1640,245,1640,1438,RULE)
    X=1674
    d.sub(X,259,'What was missing')
    d.p(X,308,'The reserved interval runs from S 4795 to S 4936. Sheet 03 left all 141 m blank, including Kentenarion. The original masonry occupies most of that view.',648,22,SUB,32)
    d.line(X,452,2333,452,RULE)
    for x,t in [(X,'Facing'),(2080,'End centres'),(2329,'Rubble gap')]:
        d.tx(x,492,t,20,TEAL,'start' if x==X else 'end',b=True)
    for n,q in enumerate(reversed(TIES)):
        y=541+n*46
        d.tx(X,y,q['id']+'   '+q['host'],22,INK,b=True)
        d.tx(2080,y,f"{q['axis_gap']:.3f} m",22,INK,'end',MONO)
        d.tx(2329,y,f"{q['nearest_rubble_m']:.3f} m",22,INK,'end',MONO)
    d.sub(X,656,'The repair at the first opening')
    closeup(d)
    d.p(X,949,'The red caps identify the two additions. At normal viewing distance they take the colour of the existing stone. The central lookout is 12.11 m wide and reaches H 17.15.',650,21,SUB,31)
    d.line(X,1094,2333,1094,RULE)
    d.sub(X,1135,'Both ends close at eye level')
    for x,t in [(X,'View'),(2075,'East gap'),(2330,'West gap')]:
        d.tx(x,1180,t,20,TEAL,'start'if x==X else'end',b=True)
    for n,(name,t)in enumerate([('SurveyReveal','First opening'),('Jetty','Pier')]):
        y=1223+n*41
        r=EXACT['sightlines'][name]['unrepaired_gaps_deg']
        d.tx(X,y,t,22,INK,b=True)
        for x,ang in zip([2075,2330],r):d.tx(x,y,num(ang,3)+'°',22,INK,'end',MONO)
    d.p(X,1320,'These gaps assume the old tower is visible. Both reduce to zero with the ties. All four joints overlap in projection from both eyes.',643,21,SUB,30)
    d.line(65,1461,2334,1461,RULE)
    d.tx(66,1498,'The wider pier strip also restores seven existing spans hidden by a drawing cutoff in sheet 03. Their original coordinates remain unchanged.',21,SUB)
    d.save('Opening')
if __name__=='__main__':witness()
